#include "gpa.h"
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <stdint.h>
#ifdef GPA_CAPTURE_STACKS
#include <execinfo.h>
#endif

#define GPA_MAGIC_ALIVE 0xA110C001u
#define GPA_MAGIC_FREED 0xDEADBEEFu
#define GPA_SLOTS_PER_SLAB 64
#define GPA_POISON_ALLOC 0xAA
#define GPA_POISON_FREE 0xDD

/* header size, rounded so the payload right after it stays well
 * aligned for any type */
#define GPA_HEADER_SIZE (sizeof(AllocHeader))

static const size_t BUCKET_SIZES[GPA_NUM_BUCKETS] = {
    16, 32, 64, 128, 256, 512, 1024, 2048, 4096
};

#ifdef GPA_CAPTURE_STACKS
static void capture_allocation_stack(AllocHeader *header) {
    header->allocation_stack_count =
        backtrace(header->allocation_stack, 16);
}

static void print_allocation_stack(AllocHeader *header) {
    char **symbols = backtrace_symbols(
        header->allocation_stack, header->allocation_stack_count
    );
    if (!symbols) return;
    for (int i = 1; i < header->allocation_stack_count; i++) {
        fprintf(stderr, "    %s\n", symbols[i]);
    }
    free(symbols);
}
#endif

GeneralPurposeAllocator *crow_gpa_create(void) {
    GeneralPurposeAllocator *gpa = (GeneralPurposeAllocator*)malloc(sizeof(*gpa));
    if (!gpa) return NULL;
    crow_gpa_init(gpa);
    return gpa;
}

size_t crow_gpa_destroy(GeneralPurposeAllocator *gpa) {
    if (!gpa) return 0;
    size_t leaks = crow_gpa_deinit(gpa);
    free(gpa);
    return leaks;
}

void crow_gpa_init(GeneralPurposeAllocator *gpa) {
    memset(gpa, 0, sizeof(*gpa));
    for (int i = 0; i < GPA_NUM_BUCKETS; i++) {
        gpa->buckets[i].slot_payload_size = BUCKET_SIZES[i];
        gpa->buckets[i].free_list = NULL;
        gpa->buckets[i].slabs = NULL;
        gpa->buckets[i].slots_per_slab = GPA_SLOTS_PER_SLAB;
    }
}

static int bucket_index_for_size(size_t size) {
    for (int i = 0; i < GPA_NUM_BUCKETS; i++) {
        if (size <= BUCKET_SIZES[i]) return i;
    }
    return -1; /* too big: goes to large-allocation path */
}

static void live_list_push(GeneralPurposeAllocator *gpa, AllocHeader *h) {
    h->prev = NULL;
    h->next = gpa->live_list;
    if (gpa->live_list) gpa->live_list->prev = h;
    gpa->live_list = h;
}

static void live_list_remove(GeneralPurposeAllocator *gpa, AllocHeader *h) {
    if (h->prev) h->prev->next = h->next;
    else gpa->live_list = h->next;
    if (h->next) h->next->prev = h->prev;
}

/* Grow a bucket by malloc'ing one new slab and threading all of its
 * slots onto the bucket's free list. */
static int bucket_grow(Bucket *b, size_t *bytes_from_os) {
    size_t slot_total = GPA_HEADER_SIZE + b->slot_payload_size;
    size_t slab_bytes = slot_total * b->slots_per_slab;

    void *mem = malloc(slab_bytes);
    if (!mem) return 0;

    Slab *slab = malloc(sizeof(Slab));
    if (!slab) {
        free(mem);
        return 0;
    }
    slab->base = mem;
    slab->next = b->slabs;
    b->slabs = slab;

    for (size_t i = 0; i < b->slots_per_slab; i++) {
        unsigned char *slot = (unsigned char *) mem + i * slot_total;
        AllocHeader *h = (AllocHeader *) slot;
        h->magic = GPA_MAGIC_FREED;
        h->bucket_index = -2; /* -2 == "never used yet", harmless placeholder */
        void *payload = slot + GPA_HEADER_SIZE;
        FreeNode *node = (FreeNode *) payload;
        node->next = b->free_list;
        b->free_list = node;
    }

    *bytes_from_os += slab_bytes + sizeof(Slab);
    return 1;
}

void *crow_gpa_alloc(GeneralPurposeAllocator *gpa, size_t size) {
    if (size == 0) size = 1;
    gpa->alloc_count++;

    int idx = bucket_index_for_size(size);

    if (idx == -1) {
        /* Large allocation: direct malloc, header glued on front. */
        void *mem = malloc(GPA_HEADER_SIZE + size);
        if (!mem) return NULL;
        AllocHeader *h = (AllocHeader *) mem;
        h->size = size;
        h->bucket_index = -1;
        h->magic = GPA_MAGIC_ALIVE;
#ifdef GPA_CAPTURE_STACKS
        capture_allocation_stack(h);
#endif
        live_list_push(gpa, h);

        gpa->live_allocations++;
        gpa->total_bytes_requested += size;
        gpa->total_bytes_from_os += GPA_HEADER_SIZE + size;

        void *payload = (unsigned char *) mem + GPA_HEADER_SIZE;
        memset(payload, GPA_POISON_ALLOC, size);
        return payload;
    }

    Bucket *b = &gpa->buckets[idx];
    if (!b->free_list) {
        if (!bucket_grow(b, &gpa->total_bytes_from_os)) return NULL;
    }

    FreeNode *node = b->free_list;
    b->free_list = node->next;

    void *payload = (void *) node;
    AllocHeader *h = (AllocHeader *) ((unsigned char *) payload - GPA_HEADER_SIZE);
    h->size = size;
    h->bucket_index = idx;
    h->magic = GPA_MAGIC_ALIVE;
#ifdef GPA_CAPTURE_STACKS
    capture_allocation_stack(h);
#endif
    live_list_push(gpa, h);

    gpa->live_allocations++;
    gpa->total_bytes_requested += size;

    memset(payload, GPA_POISON_ALLOC, b->slot_payload_size);
    return payload;
}

void crow_gpa_free(GeneralPurposeAllocator *gpa, void *ptr) {
    if (!ptr) return;
    gpa->free_count++;

    AllocHeader *h = (AllocHeader *) ((unsigned char *) ptr - GPA_HEADER_SIZE);

    if (h->magic == GPA_MAGIC_FREED) {
        fprintf(stderr,
                "[gpa] FATAL: double free detected at %p (size=%zu)\n",
                ptr, h->size);
        abort();
    }
    if (h->magic != GPA_MAGIC_ALIVE) {
        fprintf(stderr,
                "[gpa] FATAL: free() on invalid/corrupted pointer %p "
                "(bad header magic 0x%x)\n", ptr, h->magic);
        abort();
    }

    live_list_remove(gpa, h);
    gpa->live_allocations--;
    gpa->total_bytes_requested -= h->size;

    if (h->bucket_index == -1) {
        h->magic = GPA_MAGIC_FREED;
        free(h); /* frees header + payload together */
        return;
    }

    Bucket *b = &gpa->buckets[h->bucket_index];
    memset(ptr, GPA_POISON_FREE, b->slot_payload_size);
    h->magic = GPA_MAGIC_FREED;

    FreeNode *node = (FreeNode *) ptr;
    node->next = b->free_list;
    b->free_list = node;
}

void *crow_gpa_realloc(GeneralPurposeAllocator *gpa, void *ptr, size_t new_size) {
    if (!ptr) return crow_gpa_alloc(gpa, new_size);
    if (new_size == 0) {
        crow_gpa_free(gpa, ptr);
        return NULL;
    }

    AllocHeader *h = (AllocHeader *) ((unsigned char *) ptr - GPA_HEADER_SIZE);
    if (h->magic != GPA_MAGIC_ALIVE) {
        fprintf(stderr, "[gpa] FATAL: realloc() on invalid pointer %p\n", ptr);
        abort();
    }

    /* If it still fits in the same bucket's slot, just update size. */
    if (h->bucket_index >= 0) {
        size_t cap = gpa->buckets[h->bucket_index].slot_payload_size;
        if (new_size <= cap) {
            gpa->total_bytes_requested += (new_size - h->size);
            h->size = new_size;
            return ptr;
        }
    }

    void *new_ptr = crow_gpa_alloc(gpa, new_size);
    if (!new_ptr) return NULL;
    size_t copy = h->size < new_size ? h->size : new_size;
    memcpy(new_ptr, ptr, copy);
    crow_gpa_free(gpa, ptr);
    return new_ptr;
}

size_t crow_gpa_deinit(GeneralPurposeAllocator *gpa) {
    size_t leaks = 0;
    for (AllocHeader *h = gpa->live_list; h; h = h->next) {
        leaks++;
        void *payload = (unsigned char *) h + GPA_HEADER_SIZE;
        if (h->bucket_index == -1) {
            fprintf(stderr,
                    "[gpa] LEAK: %p, %zu bytes (large allocation)\n",
                    payload, h->size);
        } else {
            fprintf(stderr,
                    "[gpa] LEAK: %p, %zu bytes (bucket class %zu)\n",
                    payload, h->size,
                    gpa->buckets[h->bucket_index].slot_payload_size);
        }
#ifdef GPA_CAPTURE_STACKS
        print_allocation_stack(h);
#endif
    }

    /* Free large allocations still on the live list (their backing
     * memory is just malloc(header+payload), one free() each). */
    AllocHeader *h = gpa->live_list;
    while (h) {
        AllocHeader *next = h->next;
        if (h->bucket_index == -1) free(h);
        h = next;
    }

    for (int i = 0; i < GPA_NUM_BUCKETS; i++) {
        Slab *s = gpa->buckets[i].slabs;
        while (s) {
            Slab *next = s->next;
            free(s->base);
            free(s);
            s = next;
        }
    }

    memset(gpa, 0, sizeof(*gpa));
    return leaks;
}