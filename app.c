#ifndef GPA_H
#define GPA_H

#include <stddef.h>

/*
 * A simplified general purpose allocator, modeled after Zig's
 * std.heap.GeneralPurposeAllocator.
 *
 * Small/medium allocations are served from fixed-size "buckets"
 * (size classes). Each bucket owns a list of malloc'd slabs that are
 * carved into equal-size slots; free slots are threaded together
 * into an intrusive singly linked free list (the freed slot's own
 * payload bytes store the "next" pointer -- no extra memory needed).
 * Large allocations bypass the buckets and go straight to malloc.
 *
 * Every live allocation carries a small header used to:
 *   - remember which bucket (or "large") it came from, for free()
 *   - detect double-free / corruption via a magic value
 *   - track all live allocations in a doubly linked list, so leaks
 *     can be reported at crow_gpa_deinit() time (like Zig's leak checker)
 */

#define GPA_NUM_BUCKETS 9 /* payload sizes: 16,32,64,...,4096 */

typedef struct FreeNode {
	struct FreeNode* next;
} FreeNode;

typedef struct Slab {
	struct Slab* next;
	void*		 base; /* pointer returned by malloc, for freeing the slab */
} Slab;

typedef struct Bucket {
	size_t	  slot_payload_size; /* usable bytes per slot in this bucket */
	FreeNode* free_list;
	Slab*	  slabs;
	size_t	  slots_per_slab;
} Bucket;

typedef struct AllocHeader {
	struct AllocHeader* prev;
	struct AllocHeader* next;
	size_t				size; /* bytes actually requested by the caller */
	int bucket_index; /* -1 if this is a large (direct malloc) allocation */
	unsigned magic;	  /* GPA_MAGIC_ALIVE or GPA_MAGIC_FREED */
#ifdef GPA_CAPTURE_STACKS
	void* allocation_stack[16];
	int allocation_stack_count;
#endif
} AllocHeader;

typedef struct GeneralPurposeAllocator {
	Bucket		 buckets[GPA_NUM_BUCKETS];
	AllocHeader* live_list; /* doubly linked list of all live allocations */

	/* stats */
	size_t live_allocations;
	size_t total_bytes_requested; /* currently live, requested bytes */
	size_t total_bytes_from_os;	  /* malloc'd for slabs + large allocs */
	size_t alloc_count;			  /* lifetime count of crow_gpa_alloc calls */
	size_t free_count;			  /* lifetime count of crow_gpa_free calls */
} GeneralPurposeAllocator;

GeneralPurposeAllocator* crow_gpa_create(void);
size_t crow_gpa_destroy(GeneralPurposeAllocator* gpa);

void crow_gpa_init(GeneralPurposeAllocator* gpa);

/* Allocate `size` bytes. Returns NULL on OOM. */
void* crow_gpa_alloc(GeneralPurposeAllocator* gpa, size_t size);

/* Free a pointer previously returned by crow_gpa_alloc/crow_gpa_realloc.
 * Aborts the process with a diagnostic message on double-free or
 * corruption (matches Zig GPA's safety-checked behavior in debug). */
void crow_gpa_free(GeneralPurposeAllocator* gpa, void* ptr);

/* Resize an allocation, preserving contents up to min(old,new) size.
 * NULL ptr behaves like crow_gpa_alloc; new_size 0 behaves like crow_gpa_free
 * and returns NULL. */
void* crow_gpa_realloc(GeneralPurposeAllocator* gpa, void* ptr, size_t new_size);

/* Tear down the allocator. Reports any still-live allocations as
 * leaks (prints file? -- we only have size/callsite-free info here,
 * so it prints pointer + size + bucket), then frees all backing
 * memory. Returns the number of leaks found. */
size_t crow_gpa_deinit(GeneralPurposeAllocator* gpa);

#endif /* GPA_H */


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

#ifndef MODULE_c
#define MODULE_c

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif

#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif

#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif

#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif

#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif

#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif

#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif


#ifndef CROW_ERROR_TYPE_TYPEDEF
#define CROW_ERROR_TYPE_TYPEDEF
#line 1 "/home/andydevs69420/Documents/crowc/core/c.rv"
typedef struct Error Error;
#endif

#line 103 "/home/andydevs69420/Documents/crowc/core/c.rv"
void* c_memory_alloc(size_t size);
#line 115 "/home/andydevs69420/Documents/crowc/core/c.rv"
void* c_memory_alloc_zeroed(size_t count, size_t size);
#line 128 "/home/andydevs69420/Documents/crowc/core/c.rv"
void* c_memory_realloc(void* buffer, size_t size);
#line 138 "/home/andydevs69420/Documents/crowc/core/c.rv"
void c_memory_free(void* ptr);
#line 150 "/home/andydevs69420/Documents/crowc/core/c.rv"
void* c_memory_copy(void* dst, void* src, size_t size);
#line 162 "/home/andydevs69420/Documents/crowc/core/c.rv"
void* c_memory_move(void* dst, void* src, size_t size);
#line 174 "/home/andydevs69420/Documents/crowc/core/c.rv"
void* c_memory_set(void* dst, int32_t value, size_t size);
#line 187 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_memory_compare(void* left, void* right, size_t size);
#line 199 "/home/andydevs69420/Documents/crowc/core/c.rv"
void* c_memory_find(void* value, int32_t byte, size_t size);
#line 213 "/home/andydevs69420/Documents/crowc/core/c.rv"
size_t c_string_length(char* value);
#line 225 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_string_compare(char* left, char* right);
#line 238 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_string_ncompare(char* left, char* right, size_t limit);
#line 250 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_string_compare_locale(char* left, char* right);
#line 261 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_find(char* value, char* needle);
#line 272 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_find_char(char* value, int32_t character);
#line 283 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_find_last_char(char* value, int32_t character);
#line 294 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_find_any(char* value, char* set);
#line 305 "/home/andydevs69420/Documents/crowc/core/c.rv"
size_t c_string_span(char* value, char* set);
#line 316 "/home/andydevs69420/Documents/crowc/core/c.rv"
size_t c_string_span_excluding(char* value, char* set);
#line 327 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_copy(char* dst, char* src);
#line 340 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_ncopy(char* dst, char* src, size_t limit);
#line 351 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_append(char* dst, char* src);
#line 365 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_nappend(char* dst, char* src, size_t limit);
#line 378 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_token(char* value, char* delimiters);
#line 389 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_error(int32_t code);
#line 404 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_parse_i32(char* value);
#line 415 "/home/andydevs69420/Documents/crowc/core/c.rv"
int64_t c_parse_i64(char* value);
#line 426 "/home/andydevs69420/Documents/crowc/core/c.rv"
double c_parse_f64(char* value);
#line 439 "/home/andydevs69420/Documents/crowc/core/c.rv"
int64_t c_parse_i64_ex(char* value, char** end, int32_t radix);
#line 453 "/home/andydevs69420/Documents/crowc/core/c.rv"
uint64_t c_parse_u64_ex(char* value, char** end, int32_t radix);
#line 465 "/home/andydevs69420/Documents/crowc/core/c.rv"
double c_parse_f64_ex(char* value, char** end);
#line 481 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_alnum(int32_t c);
#line 491 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_alpha(int32_t c);
#line 501 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_blank(int32_t c);
#line 512 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_control(int32_t c);
#line 522 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_digit(int32_t c);
#line 534 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_graph(int32_t c);
#line 545 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_lower(int32_t c);
#line 557 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_print(int32_t c);
#line 567 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_punct(int32_t c);
#line 577 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_space(int32_t c);
#line 588 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_upper(int32_t c);
#line 599 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_hex_digit(int32_t c);
#line 609 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_to_lower(int32_t c);
#line 619 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_to_upper(int32_t c);
#line 637 "/home/andydevs69420/Documents/crowc/core/c.rv"
void* c_file_open(char* path, char* mode);
#line 647 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_close(void* stream);
#line 661 "/home/andydevs69420/Documents/crowc/core/c.rv"
size_t c_file_read(void* buffer, size_t size, size_t count, void* stream);
#line 675 "/home/andydevs69420/Documents/crowc/core/c.rv"
size_t c_file_write(void* buffer, size_t size, size_t count, void* stream);
#line 688 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_file_read_line(char* buffer, int32_t size, void* stream);
#line 699 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_write_string(char* value, void* stream);
#line 709 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_read_char(void* stream);
#line 720 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_write_char(int32_t c, void* stream);
#line 730 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_flush(void* stream);
#line 740 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_is_eof(void* stream);
#line 750 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_has_error(void* stream);
#line 760 "/home/andydevs69420/Documents/crowc/core/c.rv"
void c_file_clear_error(void* stream);
#line 770 "/home/andydevs69420/Documents/crowc/core/c.rv"
void c_file_rewind(void* stream);
#line 780 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_remove(char* path);
#line 792 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_rename(char* old_path, char* new_path);
#line 802 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_console_write_line(char* value);
#line 812 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_console_write_char(int32_t c);
#line 821 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_console_read_char(void);
#line 831 "/home/andydevs69420/Documents/crowc/core/c.rv"
void c_console_print_error(char* prefix);
#line 841 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_console_write_error_string(char* value);
#line 855 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_process_get_env(char* name);
#line 868 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_process_run(char* command);
#line 878 "/home/andydevs69420/Documents/crowc/core/c.rv"
void c_process_exit(int32_t code);
#line 887 "/home/andydevs69420/Documents/crowc/core/c.rv"
void c_process_abort(void);
#line 898 "/home/andydevs69420/Documents/crowc/core/c.rv"
void c_random_seed(uint32_t seed);
#line 907 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_random_next(void);
#ifndef CROW_ERROR_TYPE_ERROR__CREATE_PROTOTYPE
#define CROW_ERROR_TYPE_ERROR__CREATE_PROTOTYPE
#line 1 "/home/andydevs69420/Documents/crowc/core/c.rv"
Error Error__create(Error i);
#endif
#ifndef CROW_ERROR_TYPE_ERROR__NEW_PROTOTYPE
#define CROW_ERROR_TYPE_ERROR__NEW_PROTOTYPE
#line 1 "/home/andydevs69420/Documents/crowc/core/c.rv"
Error* Error__new(Error i);
#endif
#ifndef CROW_ERROR_TYPE_ERROR_FREE_PROTOTYPE
#define CROW_ERROR_TYPE_ERROR_FREE_PROTOTYPE
#line 1 "/home/andydevs69420/Documents/crowc/core/c.rv"
void Error_free(Error* self);
#endif
void c_initializer(void);

#ifndef CROW_ERROR_TYPE_DEFINITION
#define CROW_ERROR_TYPE_DEFINITION
#line 1 "/home/andydevs69420/Documents/crowc/core/c.rv"
struct Error {
    const char* file;
    char* message;
    int line;
    int column;
    bool dynamic;
};
#endif

extern GeneralPurposeAllocator crowc_gpa;

#line 103 "/home/andydevs69420/Documents/crowc/core/c.rv"
void* c_memory_alloc(size_t size) {
    #line 104 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return malloc(size);
}

#line 115 "/home/andydevs69420/Documents/crowc/core/c.rv"
void* c_memory_alloc_zeroed(size_t count, size_t size) {
    #line 116 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return calloc(count, size);
}

#line 128 "/home/andydevs69420/Documents/crowc/core/c.rv"
void* c_memory_realloc(void* buffer, size_t size) {
    #line 129 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return realloc(buffer, size);
}

#line 138 "/home/andydevs69420/Documents/crowc/core/c.rv"
void c_memory_free(void* ptr) {
    #line 139 "/home/andydevs69420/Documents/crowc/core/c.rv"
    free(ptr);
}

#line 150 "/home/andydevs69420/Documents/crowc/core/c.rv"
void* c_memory_copy(void* dst, void* src, size_t size) {
    #line 151 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return memcpy(dst, src, size);
}

#line 162 "/home/andydevs69420/Documents/crowc/core/c.rv"
void* c_memory_move(void* dst, void* src, size_t size) {
    #line 163 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return memmove(dst, src, size);
}

#line 174 "/home/andydevs69420/Documents/crowc/core/c.rv"
void* c_memory_set(void* dst, int32_t value, size_t size) {
    #line 175 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return memset(dst, value, size);
}

#line 187 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_memory_compare(void* left, void* right, size_t size) {
    #line 188 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return memcmp(left, right, size);
}

#line 199 "/home/andydevs69420/Documents/crowc/core/c.rv"
void* c_memory_find(void* value, int32_t byte, size_t size) {
    #line 200 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return memchr(value, byte, size);
}

#line 213 "/home/andydevs69420/Documents/crowc/core/c.rv"
size_t c_string_length(char* value) {
    #line 214 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strlen(value);
}

#line 225 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_string_compare(char* left, char* right) {
    #line 226 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strcmp(left, right);
}

#line 238 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_string_ncompare(char* left, char* right, size_t limit) {
    #line 239 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strncmp(left, right, limit);
}

#line 250 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_string_compare_locale(char* left, char* right) {
    #line 251 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strcoll(left, right);
}

#line 261 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_find(char* value, char* needle) {
    #line 262 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strstr(value, needle);
}

#line 272 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_find_char(char* value, int32_t character) {
    #line 273 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strchr(value, character);
}

#line 283 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_find_last_char(char* value, int32_t character) {
    #line 284 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strrchr(value, character);
}

#line 294 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_find_any(char* value, char* set) {
    #line 295 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strpbrk(value, set);
}

#line 305 "/home/andydevs69420/Documents/crowc/core/c.rv"
size_t c_string_span(char* value, char* set) {
    #line 306 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strspn(value, set);
}

#line 316 "/home/andydevs69420/Documents/crowc/core/c.rv"
size_t c_string_span_excluding(char* value, char* set) {
    #line 317 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strcspn(value, set);
}

#line 327 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_copy(char* dst, char* src) {
    #line 328 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strcpy(dst, src);
}

#line 340 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_ncopy(char* dst, char* src, size_t limit) {
    #line 341 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strncpy(dst, src, limit);
}

#line 351 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_append(char* dst, char* src) {
    #line 352 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strcat(dst, src);
}

#line 365 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_nappend(char* dst, char* src, size_t limit) {
    #line 366 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strncat(dst, src, limit);
}

#line 378 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_token(char* value, char* delimiters) {
    #line 379 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strtok(value, delimiters);
}

#line 389 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_string_error(int32_t code) {
    #line 390 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strerror(code);
}

#line 404 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_parse_i32(char* value) {
    #line 405 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return atoi(value);
}

#line 415 "/home/andydevs69420/Documents/crowc/core/c.rv"
int64_t c_parse_i64(char* value) {
    #line 416 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return atoll(value);
}

#line 426 "/home/andydevs69420/Documents/crowc/core/c.rv"
double c_parse_f64(char* value) {
    #line 427 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return atof(value);
}

#line 439 "/home/andydevs69420/Documents/crowc/core/c.rv"
int64_t c_parse_i64_ex(char* value, char** end, int32_t radix) {
    #line 440 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strtoll(value, end, radix);
}

#line 453 "/home/andydevs69420/Documents/crowc/core/c.rv"
uint64_t c_parse_u64_ex(char* value, char** end, int32_t radix) {
    #line 454 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strtoull(value, end, radix);
}

#line 465 "/home/andydevs69420/Documents/crowc/core/c.rv"
double c_parse_f64_ex(char* value, char** end) {
    #line 466 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return strtod(value, end);
}

#line 481 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_alnum(int32_t c) {
    #line 482 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return isalnum(c);
}

#line 491 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_alpha(int32_t c) {
    #line 492 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return isalpha(c);
}

#line 501 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_blank(int32_t c) {
    #line 502 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return (c == 32) || (c == 9) ? 1 : 0;
}

#line 512 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_control(int32_t c) {
    #line 513 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return iscntrl(c);
}

#line 522 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_digit(int32_t c) {
    #line 523 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return isdigit(c);
}

#line 534 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_graph(int32_t c) {
    #line 535 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return isgraph(c);
}

#line 545 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_lower(int32_t c) {
    #line 546 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return islower(c);
}

#line 557 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_print(int32_t c) {
    #line 558 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return isprint(c);
}

#line 567 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_punct(int32_t c) {
    #line 568 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return ispunct(c);
}

#line 577 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_space(int32_t c) {
    #line 578 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return isspace(c);
}

#line 588 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_upper(int32_t c) {
    #line 589 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return isupper(c);
}

#line 599 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_is_hex_digit(int32_t c) {
    #line 600 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return isxdigit(c);
}

#line 609 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_to_lower(int32_t c) {
    #line 610 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return tolower(c);
}

#line 619 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_char_to_upper(int32_t c) {
    #line 620 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return toupper(c);
}

#line 637 "/home/andydevs69420/Documents/crowc/core/c.rv"
void* c_file_open(char* path, char* mode) {
    #line 638 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return fopen(path, mode);
}

#line 647 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_close(void* stream) {
    #line 648 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return fclose(stream);
}

#line 661 "/home/andydevs69420/Documents/crowc/core/c.rv"
size_t c_file_read(void* buffer, size_t size, size_t count, void* stream) {
    #line 662 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return fread(buffer, size, count, stream);
}

#line 675 "/home/andydevs69420/Documents/crowc/core/c.rv"
size_t c_file_write(void* buffer, size_t size, size_t count, void* stream) {
    #line 676 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return fwrite(buffer, size, count, stream);
}

#line 688 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_file_read_line(char* buffer, int32_t size, void* stream) {
    #line 689 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return fgets(buffer, size, stream);
}

#line 699 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_write_string(char* value, void* stream) {
    #line 700 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return fputs(value, stream);
}

#line 709 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_read_char(void* stream) {
    #line 710 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return fgetc(stream);
}

#line 720 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_write_char(int32_t c, void* stream) {
    #line 721 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return fputc(c, stream);
}

#line 730 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_flush(void* stream) {
    #line 731 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return fflush(stream);
}

#line 740 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_is_eof(void* stream) {
    #line 741 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return feof(stream);
}

#line 750 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_has_error(void* stream) {
    #line 751 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return ferror(stream);
}

#line 760 "/home/andydevs69420/Documents/crowc/core/c.rv"
void c_file_clear_error(void* stream) {
    #line 761 "/home/andydevs69420/Documents/crowc/core/c.rv"
    clearerr(stream);
}

#line 770 "/home/andydevs69420/Documents/crowc/core/c.rv"
void c_file_rewind(void* stream) {
    #line 771 "/home/andydevs69420/Documents/crowc/core/c.rv"
    rewind(stream);
}

#line 780 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_remove(char* path) {
    #line 781 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return remove(path);
}

#line 792 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_file_rename(char* old_path, char* new_path) {
    #line 793 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return rename(old_path, new_path);
}

#line 802 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_console_write_line(char* value) {
    #line 803 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return puts(value);
}

#line 812 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_console_write_char(int32_t c) {
    #line 813 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return putchar(c);
}

#line 821 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_console_read_char(void) {
    #line 822 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return getchar();
}

#line 831 "/home/andydevs69420/Documents/crowc/core/c.rv"
void c_console_print_error(char* prefix) {
    #line 832 "/home/andydevs69420/Documents/crowc/core/c.rv"
    perror(prefix);
}

#line 841 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_console_write_error_string(char* value) {
    #line 842 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return fputs(value, stderr);
}

#line 855 "/home/andydevs69420/Documents/crowc/core/c.rv"
char* c_process_get_env(char* name) {
    #line 856 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return getenv(name);
}

#line 868 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_process_run(char* command) {
    #line 869 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return system(command);
}

#line 878 "/home/andydevs69420/Documents/crowc/core/c.rv"
void c_process_exit(int32_t code) {
    #line 879 "/home/andydevs69420/Documents/crowc/core/c.rv"
    exit(code);
}

#line 887 "/home/andydevs69420/Documents/crowc/core/c.rv"
void c_process_abort(void) {
    #line 888 "/home/andydevs69420/Documents/crowc/core/c.rv"
    abort();
}

#line 898 "/home/andydevs69420/Documents/crowc/core/c.rv"
void c_random_seed(uint32_t seed) {
    #line 899 "/home/andydevs69420/Documents/crowc/core/c.rv"
    srand(seed);
}

#line 907 "/home/andydevs69420/Documents/crowc/core/c.rv"
int32_t c_random_next(void) {
    #line 908 "/home/andydevs69420/Documents/crowc/core/c.rv"
    return rand();
}

#ifndef CROW_ERROR_TYPE_ERROR__CREATE_IMPLEMENTATION
#define CROW_ERROR_TYPE_ERROR__CREATE_IMPLEMENTATION
#line 1 "/home/andydevs69420/Documents/crowc/core/c.rv"
Error Error__create(Error i) {
    Error instance = i;
    instance.dynamic = false;
    return instance;
}
#endif

#ifndef CROW_ERROR_TYPE_ERROR__NEW_IMPLEMENTATION
#define CROW_ERROR_TYPE_ERROR__NEW_IMPLEMENTATION
#line 1 "/home/andydevs69420/Documents/crowc/core/c.rv"
Error* Error__new(Error i) {
    Error* instance = (Error*)crow_gpa_alloc(&crowc_gpa, sizeof(Error));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = i;
    instance->dynamic = true;
    return instance;
}
#endif

#ifndef CROW_ERROR_TYPE_ERROR_FREE_IMPLEMENTATION
#define CROW_ERROR_TYPE_ERROR_FREE_IMPLEMENTATION
#line 1 "/home/andydevs69420/Documents/crowc/core/c.rv"
void Error_free(Error* self) {
    if (self != NULL && self->dynamic) {
        crow_gpa_free(&crowc_gpa, self);
    }
}
#endif

void c_initializer(void) {
    static bool initialized = false;
    if (initialized) {
        return;
    }
    initialized = true;
}

#endif


#ifndef MODULE_gpa
#define MODULE_gpa

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif

#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif

#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif

#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif

#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif

#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif

#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif


#line 17 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
typedef struct gpa_FreeNode gpa_FreeNode;
#line 21 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
typedef struct gpa_Slab gpa_Slab;
#line 26 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
typedef struct gpa_Bucket gpa_Bucket;
#line 33 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
typedef struct gpa_GpaAllocHeader gpa_GpaAllocHeader;
#line 54 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
typedef struct gpa_GeneralPurposeAllocator gpa_GeneralPurposeAllocator;
#ifndef CROW_ERROR_TYPE_TYPEDEF
#define CROW_ERROR_TYPE_TYPEDEF
#line 1 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
typedef struct Error Error;
#endif
#ifndef CROW_ARRAY_ARRAY_GPA_BUCKET_9_TYPEDEF
#define CROW_ARRAY_ARRAY_GPA_BUCKET_9_TYPEDEF
typedef struct Array_gpa_Bucket_9 Array_gpa_Bucket_9;
#endif
#ifndef CROW_ARRAY_ARRAY_UINT32_T_9_TYPEDEF
#define CROW_ARRAY_ARRAY_UINT32_T_9_TYPEDEF
typedef struct Array_uint32_t_9 Array_uint32_t_9;
#endif

#line 17 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_FreeNode gpa_FreeNode__create(gpa_FreeNode i);
#line 17 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_FreeNode* gpa_FreeNode__new(gpa_FreeNode i);
#line 17 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void gpa_FreeNode_free(gpa_FreeNode* self);
#line 21 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_Slab gpa_Slab__create(gpa_Slab i);
#line 21 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_Slab* gpa_Slab__new(gpa_Slab i);
#line 21 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void gpa_Slab_free(gpa_Slab* self);
#line 26 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_Bucket gpa_Bucket__create(gpa_Bucket i);
#line 26 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_Bucket* gpa_Bucket__new(gpa_Bucket i);
#line 26 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void gpa_Bucket_free(gpa_Bucket* self);
#line 33 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_GpaAllocHeader gpa_GpaAllocHeader__create(gpa_GpaAllocHeader i);
#line 33 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_GpaAllocHeader* gpa_GpaAllocHeader__new(gpa_GpaAllocHeader i);
#line 33 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void gpa_GpaAllocHeader_free(gpa_GpaAllocHeader* self);
#line 54 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_GeneralPurposeAllocator gpa_GeneralPurposeAllocator__create(gpa_GeneralPurposeAllocator i, bool provided_buckets, bool provided_live_list, bool provided_live_allocations, bool provided_total_bytes_requested, bool provided_total_bytes_from_os, bool provided_alloc_count, bool provided_free_count);
#line 54 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_GeneralPurposeAllocator* gpa_GeneralPurposeAllocator__new(gpa_GeneralPurposeAllocator i, bool provided_buckets, bool provided_live_list, bool provided_live_allocations, bool provided_total_bytes_requested, bool provided_total_bytes_from_os, bool provided_alloc_count, bool provided_free_count);
#line 54 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void gpa_GeneralPurposeAllocator_free(gpa_GeneralPurposeAllocator* self);
#line 65 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void gpa_GeneralPurposeAllocator_construct(gpa_GeneralPurposeAllocator* self);
#line 75 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
size_t gpa_GeneralPurposeAllocator_destroy(gpa_GeneralPurposeAllocator* self);
#line 79 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void* gpa_GeneralPurposeAllocator_allocate(gpa_GeneralPurposeAllocator* self, size_t size);
#line 83 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void gpa_GeneralPurposeAllocator_release(gpa_GeneralPurposeAllocator* self, void* ptr);
#line 87 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void* gpa_GeneralPurposeAllocator_resize(gpa_GeneralPurposeAllocator* self, void* ptr, size_t new_size);
#line 92 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void* gpa_create(void);
#line 96 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
size_t gpa_destroy(void* gpa);
#line 100 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void* gpa_allocate(void* gpa, size_t size);
#line 104 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void gpa_release(void* gpa, void* ptr);
#line 108 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void* gpa_resize(void* gpa, void* ptr, size_t new_size);
#ifndef CROW_ERROR_TYPE_ERROR__CREATE_PROTOTYPE
#define CROW_ERROR_TYPE_ERROR__CREATE_PROTOTYPE
#line 1 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
Error Error__create(Error i);
#endif
#ifndef CROW_ERROR_TYPE_ERROR__NEW_PROTOTYPE
#define CROW_ERROR_TYPE_ERROR__NEW_PROTOTYPE
#line 1 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
Error* Error__new(Error i);
#endif
#ifndef CROW_ERROR_TYPE_ERROR_FREE_PROTOTYPE
#define CROW_ERROR_TYPE_ERROR_FREE_PROTOTYPE
#line 1 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void Error_free(Error* self);
#endif
#ifndef CROW_ARRAY_ARRAY_GPA_BUCKET_9_PROTOTYPE
#define CROW_ARRAY_ARRAY_GPA_BUCKET_9_PROTOTYPE
Array_gpa_Bucket_9 Array_gpa_Bucket_9__create(Array_gpa_Bucket_9 i);
size_t Array_gpa_Bucket_9_length(Array_gpa_Bucket_9 i);
#endif
#ifndef CROW_ARRAY_ARRAY_UINT32_T_9_PROTOTYPE
#define CROW_ARRAY_ARRAY_UINT32_T_9_PROTOTYPE
Array_uint32_t_9 Array_uint32_t_9__create(Array_uint32_t_9 i);
size_t Array_uint32_t_9_length(Array_uint32_t_9 i);
#endif
void gpa_initializer(void);

#line 17 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
struct gpa_FreeNode {
    bool dynamic;
};

#line 21 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
struct gpa_Slab {
    gpa_Slab* next;
    void* base;
    bool dynamic;
};

#line 26 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
struct gpa_Bucket {
    size_t slot_payload_size;
    gpa_FreeNode* free_list;
    gpa_Slab* slabs;
    size_t slots_per_slab;
    bool dynamic;
};

#line 33 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
struct gpa_GpaAllocHeader {
    gpa_GpaAllocHeader* prev;
    gpa_GpaAllocHeader* next;
    size_t size;
    int32_t bucket_index;
    uint32_t magic;
    bool dynamic;
};

#ifndef CROW_ARRAY_ARRAY_GPA_BUCKET_9_DEFINITION
#define CROW_ARRAY_ARRAY_GPA_BUCKET_9_DEFINITION
struct Array_gpa_Bucket_9 {
    gpa_Bucket elements[9];
    size_t capacity;
    size_t index;
};
#endif

#line 54 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
struct gpa_GeneralPurposeAllocator {
    Array_gpa_Bucket_9 buckets;
    gpa_GpaAllocHeader* live_list;
    size_t live_allocations;
    size_t total_bytes_requested;
    size_t total_bytes_from_os;
    size_t alloc_count;
    size_t free_count;
    bool dynamic;
};

#ifndef CROW_ERROR_TYPE_DEFINITION
#define CROW_ERROR_TYPE_DEFINITION
#line 1 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
struct Error {
    const char* file;
    char* message;
    int line;
    int column;
    bool dynamic;
};
#endif

#ifndef CROW_ARRAY_ARRAY_UINT32_T_9_DEFINITION
#define CROW_ARRAY_ARRAY_UINT32_T_9_DEFINITION
struct Array_uint32_t_9 {
    uint32_t elements[9];
    size_t capacity;
    size_t index;
};
#endif

extern GeneralPurposeAllocator crowc_gpa;
#line 41 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
const int32_t gpa_GPA_NUM_BUCKETS = 9;
#line 42 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
const uint64_t gpa_GPA_MAGIC_ALIVE = 2702229505;
#line 43 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
const uint64_t gpa_GPA_MAGIC_FREED = 3735928559;
#line 44 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
const uint32_t gpa_GPA_SLOTS_PER_SLAB = 64;
#line 45 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
const int32_t gpa_GPA_POISON_ALLOC = 170;
#line 46 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
const int32_t gpa_GPA_POISON_FREE = 221;
#line 47 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
size_t gpa_GPA_HEADER_SIZE;
#line 49 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
Array_uint32_t_9 gpa_GPA_BUCKET_SIZES = {.capacity = 9, .index = 0};

#line 17 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_FreeNode gpa_FreeNode__create(gpa_FreeNode i) {
    gpa_FreeNode instance = i;
    instance.dynamic = false;
    return instance;
}

#line 17 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_FreeNode* gpa_FreeNode__new(gpa_FreeNode i) {
    gpa_FreeNode* instance = (gpa_FreeNode*)crow_gpa_alloc(&crowc_gpa, sizeof(gpa_FreeNode));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = i;
    instance->dynamic = true;
    return instance;
}

#line 17 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void gpa_FreeNode_free(gpa_FreeNode* self) {
    if (self != NULL && self->dynamic) {
        crow_gpa_free(&crowc_gpa, self);
    }
}

#line 21 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_Slab gpa_Slab__create(gpa_Slab i) {
    gpa_Slab instance = i;
    instance.dynamic = false;
    return instance;
}

#line 21 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_Slab* gpa_Slab__new(gpa_Slab i) {
    gpa_Slab* instance = (gpa_Slab*)crow_gpa_alloc(&crowc_gpa, sizeof(gpa_Slab));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = i;
    instance->dynamic = true;
    return instance;
}

#line 21 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void gpa_Slab_free(gpa_Slab* self) {
    if (self != NULL && self->dynamic) {
        crow_gpa_free(&crowc_gpa, self);
    }
}

#line 26 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_Bucket gpa_Bucket__create(gpa_Bucket i) {
    gpa_Bucket instance = i;
    instance.dynamic = false;
    return instance;
}

#line 26 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_Bucket* gpa_Bucket__new(gpa_Bucket i) {
    gpa_Bucket* instance = (gpa_Bucket*)crow_gpa_alloc(&crowc_gpa, sizeof(gpa_Bucket));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = i;
    instance->dynamic = true;
    return instance;
}

#line 26 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void gpa_Bucket_free(gpa_Bucket* self) {
    if (self != NULL && self->dynamic) {
        crow_gpa_free(&crowc_gpa, self);
    }
}

#line 33 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_GpaAllocHeader gpa_GpaAllocHeader__create(gpa_GpaAllocHeader i) {
    gpa_GpaAllocHeader instance = i;
    instance.dynamic = false;
    return instance;
}

#line 33 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_GpaAllocHeader* gpa_GpaAllocHeader__new(gpa_GpaAllocHeader i) {
    gpa_GpaAllocHeader* instance = (gpa_GpaAllocHeader*)crow_gpa_alloc(&crowc_gpa, sizeof(gpa_GpaAllocHeader));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = i;
    instance->dynamic = true;
    return instance;
}

#line 33 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void gpa_GpaAllocHeader_free(gpa_GpaAllocHeader* self) {
    if (self != NULL && self->dynamic) {
        crow_gpa_free(&crowc_gpa, self);
    }
}

#line 54 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_GeneralPurposeAllocator gpa_GeneralPurposeAllocator__create(gpa_GeneralPurposeAllocator i, bool provided_buckets, bool provided_live_list, bool provided_live_allocations, bool provided_total_bytes_requested, bool provided_total_bytes_from_os, bool provided_alloc_count, bool provided_free_count) {
    gpa_GeneralPurposeAllocator instance = {0};
    gpa_GeneralPurposeAllocator_construct(&instance);
    if (provided_buckets) {
        instance.buckets = i.buckets;
    }
    if (provided_live_list) {
        instance.live_list = i.live_list;
    }
    if (provided_live_allocations) {
        instance.live_allocations = i.live_allocations;
    }
    if (provided_total_bytes_requested) {
        instance.total_bytes_requested = i.total_bytes_requested;
    }
    if (provided_total_bytes_from_os) {
        instance.total_bytes_from_os = i.total_bytes_from_os;
    }
    if (provided_alloc_count) {
        instance.alloc_count = i.alloc_count;
    }
    if (provided_free_count) {
        instance.free_count = i.free_count;
    }
    instance.dynamic = false;
    return instance;
}

#line 54 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
gpa_GeneralPurposeAllocator* gpa_GeneralPurposeAllocator__new(gpa_GeneralPurposeAllocator i, bool provided_buckets, bool provided_live_list, bool provided_live_allocations, bool provided_total_bytes_requested, bool provided_total_bytes_from_os, bool provided_alloc_count, bool provided_free_count) {
    gpa_GeneralPurposeAllocator* instance = (gpa_GeneralPurposeAllocator*)crow_gpa_alloc(&crowc_gpa, sizeof(gpa_GeneralPurposeAllocator));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = (gpa_GeneralPurposeAllocator){0};
    gpa_GeneralPurposeAllocator_construct(instance);
    if (provided_buckets) {
        instance->buckets = i.buckets;
    }
    if (provided_live_list) {
        instance->live_list = i.live_list;
    }
    if (provided_live_allocations) {
        instance->live_allocations = i.live_allocations;
    }
    if (provided_total_bytes_requested) {
        instance->total_bytes_requested = i.total_bytes_requested;
    }
    if (provided_total_bytes_from_os) {
        instance->total_bytes_from_os = i.total_bytes_from_os;
    }
    if (provided_alloc_count) {
        instance->alloc_count = i.alloc_count;
    }
    if (provided_free_count) {
        instance->free_count = i.free_count;
    }
    instance->dynamic = true;
    return instance;
}

#line 54 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void gpa_GeneralPurposeAllocator_free(gpa_GeneralPurposeAllocator* self) {
    if (self != NULL && self->dynamic) {
        crow_gpa_free(&crowc_gpa, self);
    }
}

#line 65 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void gpa_GeneralPurposeAllocator_construct(gpa_GeneralPurposeAllocator* self) {
    #line 67 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
    {
        int32_t i = 0;
        for (; i < gpa_GPA_NUM_BUCKETS; i++) {
            #line 68 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
            self->buckets.elements[i].slot_payload_size = gpa_GPA_BUCKET_SIZES.elements[i];
            #line 69 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
            self->buckets.elements[i].free_list = NULL;
            #line 70 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
            self->buckets.elements[i].slabs = NULL;
            #line 71 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
            self->buckets.elements[i].slots_per_slab = gpa_GPA_SLOTS_PER_SLAB;
        }
    }
}

#line 75 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
size_t gpa_GeneralPurposeAllocator_destroy(gpa_GeneralPurposeAllocator* self) {
    #line 76 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
    return 0;
}

#line 79 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void* gpa_GeneralPurposeAllocator_allocate(gpa_GeneralPurposeAllocator* self, size_t size) {
    #line 80 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
    return NULL;
}

#line 83 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void gpa_GeneralPurposeAllocator_release(gpa_GeneralPurposeAllocator* self, void* ptr) {
    #line 84 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
    return;
}

#line 87 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void* gpa_GeneralPurposeAllocator_resize(gpa_GeneralPurposeAllocator* self, void* ptr, size_t new_size) {
    #line 88 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
    return NULL;
}

#line 92 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void* gpa_create(void) {
    #line 93 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
    return crow_gpa_create();
}

#line 96 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
size_t gpa_destroy(void* gpa) {
    #line 97 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
    return crow_gpa_destroy(gpa);
}

#line 100 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void* gpa_allocate(void* gpa, size_t size) {
    #line 101 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
    return crow_gpa_alloc(gpa, size);
}

#line 104 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void gpa_release(void* gpa, void* ptr) {
    #line 105 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
    crow_gpa_free(gpa, ptr);
}

#line 108 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void* gpa_resize(void* gpa, void* ptr, size_t new_size) {
    #line 109 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
    return crow_gpa_realloc(gpa, ptr, new_size);
}

#ifndef CROW_ERROR_TYPE_ERROR__CREATE_IMPLEMENTATION
#define CROW_ERROR_TYPE_ERROR__CREATE_IMPLEMENTATION
#line 1 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
Error Error__create(Error i) {
    Error instance = i;
    instance.dynamic = false;
    return instance;
}
#endif

#ifndef CROW_ERROR_TYPE_ERROR__NEW_IMPLEMENTATION
#define CROW_ERROR_TYPE_ERROR__NEW_IMPLEMENTATION
#line 1 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
Error* Error__new(Error i) {
    Error* instance = (Error*)crow_gpa_alloc(&crowc_gpa, sizeof(Error));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = i;
    instance->dynamic = true;
    return instance;
}
#endif

#ifndef CROW_ERROR_TYPE_ERROR_FREE_IMPLEMENTATION
#define CROW_ERROR_TYPE_ERROR_FREE_IMPLEMENTATION
#line 1 "/home/andydevs69420/Documents/crowc/core/gpa/gpa.rv"
void Error_free(Error* self) {
    if (self != NULL && self->dynamic) {
        crow_gpa_free(&crowc_gpa, self);
    }
}
#endif

#ifndef CROW_ARRAY_ARRAY_GPA_BUCKET_9_HELPERS
#define CROW_ARRAY_ARRAY_GPA_BUCKET_9_HELPERS
Array_gpa_Bucket_9 Array_gpa_Bucket_9__create(Array_gpa_Bucket_9 i) {
    Array_gpa_Bucket_9 instance = i;
    return instance;
}
size_t Array_gpa_Bucket_9_length(Array_gpa_Bucket_9 i) {
    return i.capacity;
}
#endif

#ifndef CROW_ARRAY_ARRAY_UINT32_T_9_HELPERS
#define CROW_ARRAY_ARRAY_UINT32_T_9_HELPERS
Array_uint32_t_9 Array_uint32_t_9__create(Array_uint32_t_9 i) {
    Array_uint32_t_9 instance = i;
    return instance;
}
size_t Array_uint32_t_9_length(Array_uint32_t_9 i) {
    return i.capacity;
}
#endif

void gpa_initializer(void) {
    static bool initialized = false;
    if (initialized) {
        return;
    }
    initialized = true;
    gpa_GPA_HEADER_SIZE = sizeof(gpa_GpaAllocHeader);
    gpa_GPA_BUCKET_SIZES = Array_uint32_t_9__create((Array_uint32_t_9){.elements = {16, 32, 64, 128, 256, 512, 1024, 2048, 4096}, .capacity = 9, .index = 9});
}

#endif


#ifndef MODULE_io
#define MODULE_io

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif

#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif

#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif

#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif

#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif

#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif

#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif


#ifndef CROW_ERROR_TYPE_TYPEDEF
#define CROW_ERROR_TYPE_TYPEDEF
#line 1 "/home/andydevs69420/Documents/crowc/core/io.rv"
typedef struct Error Error;
#endif

#line 3 "/home/andydevs69420/Documents/crowc/core/io.rv"
void io_print(char* s);
#line 12 "/home/andydevs69420/Documents/crowc/core/io.rv"
void io_println(char* s);
#line 17 "/home/andydevs69420/Documents/crowc/core/io.rv"
char* io_scan(char* prompt);
#line 60 "/home/andydevs69420/Documents/crowc/core/io.rv"
void io_free_string(char* s);
#ifndef CROW_ERROR_TYPE_ERROR__CREATE_PROTOTYPE
#define CROW_ERROR_TYPE_ERROR__CREATE_PROTOTYPE
#line 1 "/home/andydevs69420/Documents/crowc/core/io.rv"
Error Error__create(Error i);
#endif
#ifndef CROW_ERROR_TYPE_ERROR__NEW_PROTOTYPE
#define CROW_ERROR_TYPE_ERROR__NEW_PROTOTYPE
#line 1 "/home/andydevs69420/Documents/crowc/core/io.rv"
Error* Error__new(Error i);
#endif
#ifndef CROW_ERROR_TYPE_ERROR_FREE_PROTOTYPE
#define CROW_ERROR_TYPE_ERROR_FREE_PROTOTYPE
#line 1 "/home/andydevs69420/Documents/crowc/core/io.rv"
void Error_free(Error* self);
#endif
void io_initializer(void);

#ifndef CROW_ERROR_TYPE_DEFINITION
#define CROW_ERROR_TYPE_DEFINITION
#line 1 "/home/andydevs69420/Documents/crowc/core/io.rv"
struct Error {
    const char* file;
    char* message;
    int line;
    int column;
    bool dynamic;
};
#endif

extern GeneralPurposeAllocator crowc_gpa;

#line 3 "/home/andydevs69420/Documents/crowc/core/io.rv"
void io_print(char* s) {
    #line 4 "/home/andydevs69420/Documents/crowc/core/io.rv"
    size_t length = c_string_length(s);
    #line 5 "/home/andydevs69420/Documents/crowc/core/io.rv"
    size_t index = 0;
    #line 6 "/home/andydevs69420/Documents/crowc/core/io.rv"
    while (index < length) {
        #line 7 "/home/andydevs69420/Documents/crowc/core/io.rv"
        c_console_write_char(((int32_t)(s[index])));
        #line 8 "/home/andydevs69420/Documents/crowc/core/io.rv"
        index++;
    }
}

#line 12 "/home/andydevs69420/Documents/crowc/core/io.rv"
void io_println(char* s) {
    #line 13 "/home/andydevs69420/Documents/crowc/core/io.rv"
    io_print(s);
    #line 14 "/home/andydevs69420/Documents/crowc/core/io.rv"
    c_console_write_char(10);
}

#line 17 "/home/andydevs69420/Documents/crowc/core/io.rv"
char* io_scan(char* prompt) {
    #line 18 "/home/andydevs69420/Documents/crowc/core/io.rv"
    io_print(prompt);
    #line 19 "/home/andydevs69420/Documents/crowc/core/io.rv"
    c_file_flush(NULL);
    #line 21 "/home/andydevs69420/Documents/crowc/core/io.rv"
    size_t capacity = 16;
    #line 22 "/home/andydevs69420/Documents/crowc/core/io.rv"
    char* buffer = c_memory_alloc(capacity);
    #line 23 "/home/andydevs69420/Documents/crowc/core/io.rv"
    if (buffer == NULL) {
        #line 24 "/home/andydevs69420/Documents/crowc/core/io.rv"
        return NULL;
    }
    #line 27 "/home/andydevs69420/Documents/crowc/core/io.rv"
    char* result = buffer;
    #line 28 "/home/andydevs69420/Documents/crowc/core/io.rv"
    buffer[0] = '\000';
    #line 30 "/home/andydevs69420/Documents/crowc/core/io.rv"
    size_t length = 0;
    #line 31 "/home/andydevs69420/Documents/crowc/core/io.rv"
    int32_t character = c_console_read_char();
    #line 32 "/home/andydevs69420/Documents/crowc/core/io.rv"
    while ((character != -(1)) && (character != 10)) {
        #line 33 "/home/andydevs69420/Documents/crowc/core/io.rv"
        if ((length + 1) >= capacity) {
            #line 34 "/home/andydevs69420/Documents/crowc/core/io.rv"
            size_t new_capacity = capacity * 2;
            #line 35 "/home/andydevs69420/Documents/crowc/core/io.rv"
            if (new_capacity <= capacity) {
                #line 36 "/home/andydevs69420/Documents/crowc/core/io.rv"
                c_memory_free(buffer);
                #line 37 "/home/andydevs69420/Documents/crowc/core/io.rv"
                return NULL;
            }
            #line 40 "/home/andydevs69420/Documents/crowc/core/io.rv"
            void* allocated = c_memory_realloc(buffer, new_capacity);
            #line 41 "/home/andydevs69420/Documents/crowc/core/io.rv"
            if (allocated == NULL) {
                #line 42 "/home/andydevs69420/Documents/crowc/core/io.rv"
                c_memory_free(buffer);
                #line 43 "/home/andydevs69420/Documents/crowc/core/io.rv"
                return NULL;
            }
            #line 46 "/home/andydevs69420/Documents/crowc/core/io.rv"
            buffer = allocated;
            #line 47 "/home/andydevs69420/Documents/crowc/core/io.rv"
            result = buffer;
            #line 48 "/home/andydevs69420/Documents/crowc/core/io.rv"
            capacity = new_capacity;
        }
        #line 51 "/home/andydevs69420/Documents/crowc/core/io.rv"
        buffer[length] = ((char)(character));
        #line 52 "/home/andydevs69420/Documents/crowc/core/io.rv"
        length++;
        #line 53 "/home/andydevs69420/Documents/crowc/core/io.rv"
        buffer[length] = '\000';
        #line 54 "/home/andydevs69420/Documents/crowc/core/io.rv"
        character = c_console_read_char();
    }
    #line 57 "/home/andydevs69420/Documents/crowc/core/io.rv"
    return result;
}

#line 60 "/home/andydevs69420/Documents/crowc/core/io.rv"
void io_free_string(char* s) {
    #line 61 "/home/andydevs69420/Documents/crowc/core/io.rv"
    c_memory_free(s);
}

#ifndef CROW_ERROR_TYPE_ERROR__CREATE_IMPLEMENTATION
#define CROW_ERROR_TYPE_ERROR__CREATE_IMPLEMENTATION
#line 1 "/home/andydevs69420/Documents/crowc/core/io.rv"
Error Error__create(Error i) {
    Error instance = i;
    instance.dynamic = false;
    return instance;
}
#endif

#ifndef CROW_ERROR_TYPE_ERROR__NEW_IMPLEMENTATION
#define CROW_ERROR_TYPE_ERROR__NEW_IMPLEMENTATION
#line 1 "/home/andydevs69420/Documents/crowc/core/io.rv"
Error* Error__new(Error i) {
    Error* instance = (Error*)crow_gpa_alloc(&crowc_gpa, sizeof(Error));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = i;
    instance->dynamic = true;
    return instance;
}
#endif

#ifndef CROW_ERROR_TYPE_ERROR_FREE_IMPLEMENTATION
#define CROW_ERROR_TYPE_ERROR_FREE_IMPLEMENTATION
#line 1 "/home/andydevs69420/Documents/crowc/core/io.rv"
void Error_free(Error* self) {
    if (self != NULL && self->dynamic) {
        crow_gpa_free(&crowc_gpa, self);
    }
}
#endif

void io_initializer(void) {
    static bool initialized = false;
    if (initialized) {
        return;
    }
    initialized = true;
}

#endif


#ifndef MODULE_gpa_test
#define MODULE_gpa_test

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#if defined(_WIN32) || defined(_WIN64)
#define OSWIN 1
#else
#define OSWIN 0
#endif

#if defined(__APPLE__) && defined(__MACH__)
#define OSMAC 1
#else
#define OSMAC 0
#endif

#if defined(__linux__) || defined(__ANDROID__)
#define OSLINUX 1
#else
#define OSLINUX 0
#endif

#if defined(__FreeBSD__) || defined(__NetBSD__) || defined(__OpenBSD__) || defined(__DragonFly__)
#define OSBSD 1
#else
#define OSBSD 0
#endif

#if defined(__ANDROID__)
#define TERMUX 1
#else
#define TERMUX 0
#endif

#if UINTPTR_MAX == UINT32_MAX
#define BIT32 1
#define BIT64 0
#elif UINTPTR_MAX == UINT64_MAX
#define BIT32 0
#define BIT64 1
#else
#define BIT32 0
#define BIT64 0
#endif

#if defined(__x86_64__) || defined(__amd64__) || defined(_M_X64)
#define ARCH_X86 0
#define ARCH_X86_64 1
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__i386__) || defined(_M_IX86)
#define ARCH_X86 1
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#elif defined(__aarch64__) || defined(_M_ARM64)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 1
#elif defined(__arm__) || defined(_M_ARM)
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 1
#define ARCH_AARCH64 0
#else
#define ARCH_X86 0
#define ARCH_X86_64 0
#define ARCH_ARM 0
#define ARCH_AARCH64 0
#endif


#ifndef CROW_ERROR_TYPE_TYPEDEF
#define CROW_ERROR_TYPE_TYPEDEF
#line 1 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
typedef struct Error Error;
#endif
#ifndef CROW_ARRAY_ARRAY_GPA_BUCKET_9_TYPEDEF
#define CROW_ARRAY_ARRAY_GPA_BUCKET_9_TYPEDEF
typedef struct Array_gpa_Bucket_9 Array_gpa_Bucket_9;
#endif

#line 8 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
void gpa_test_main(void);
#ifndef CROW_ERROR_TYPE_ERROR__CREATE_PROTOTYPE
#define CROW_ERROR_TYPE_ERROR__CREATE_PROTOTYPE
#line 1 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
Error Error__create(Error i);
#endif
#ifndef CROW_ERROR_TYPE_ERROR__NEW_PROTOTYPE
#define CROW_ERROR_TYPE_ERROR__NEW_PROTOTYPE
#line 1 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
Error* Error__new(Error i);
#endif
#ifndef CROW_ERROR_TYPE_ERROR_FREE_PROTOTYPE
#define CROW_ERROR_TYPE_ERROR_FREE_PROTOTYPE
#line 1 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
void Error_free(Error* self);
#endif
#ifndef CROW_ARRAY_ARRAY_GPA_BUCKET_9_PROTOTYPE
#define CROW_ARRAY_ARRAY_GPA_BUCKET_9_PROTOTYPE
Array_gpa_Bucket_9 Array_gpa_Bucket_9__create(Array_gpa_Bucket_9 i);
size_t Array_gpa_Bucket_9_length(Array_gpa_Bucket_9 i);
#endif
void gpa_test_initializer(void);

#ifndef CROW_ERROR_TYPE_DEFINITION
#define CROW_ERROR_TYPE_DEFINITION
#line 1 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
struct Error {
    const char* file;
    char* message;
    int line;
    int column;
    bool dynamic;
};
#endif

#ifndef CROW_ARRAY_ARRAY_GPA_BUCKET_9_DEFINITION
#define CROW_ARRAY_ARRAY_GPA_BUCKET_9_DEFINITION
struct Array_gpa_Bucket_9 {
    gpa_Bucket elements[9];
    size_t capacity;
    size_t index;
};
#endif

GeneralPurposeAllocator crowc_gpa;

#line 8 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
void gpa_test_main(void) {
    #line 10 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
    gpa_GeneralPurposeAllocator* const allocator = gpa_GeneralPurposeAllocator__new((gpa_GeneralPurposeAllocator){.buckets = {.capacity = 9, .index = 0}}, false, false, false, false, false, false, false);
    #line 12 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
    if (OSWIN) {
        #line 13 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
        io_println("Windows");
    } else if (OSMAC) {
        #line 15 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
        io_println("MacOS");
    } else if (OSLINUX) {
        #line 17 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
        io_println("Linux");
    } else if (OSBSD) {
        #line 19 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
        io_println("BSD");
    } else {
        #line 21 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
        io_println("Unknown OS");
    }
    #line 25 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
    gpa_GeneralPurposeAllocator_destroy(allocator);
    #line 26 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
    gpa_GeneralPurposeAllocator_free(allocator);
}

#ifndef CROW_ERROR_TYPE_ERROR__CREATE_IMPLEMENTATION
#define CROW_ERROR_TYPE_ERROR__CREATE_IMPLEMENTATION
#line 1 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
Error Error__create(Error i) {
    Error instance = i;
    instance.dynamic = false;
    return instance;
}
#endif

#ifndef CROW_ERROR_TYPE_ERROR__NEW_IMPLEMENTATION
#define CROW_ERROR_TYPE_ERROR__NEW_IMPLEMENTATION
#line 1 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
Error* Error__new(Error i) {
    Error* instance = (Error*)crow_gpa_alloc(&crowc_gpa, sizeof(Error));
    if (instance == NULL) {
        fprintf(stderr, "%s:%d::OOM\n", __FILE__, __LINE__);
        exit(EXIT_FAILURE);
    }
    *instance = i;
    instance->dynamic = true;
    return instance;
}
#endif

#ifndef CROW_ERROR_TYPE_ERROR_FREE_IMPLEMENTATION
#define CROW_ERROR_TYPE_ERROR_FREE_IMPLEMENTATION
#line 1 "/home/andydevs69420/Documents/crowc/tests/gpa.test.rv"
void Error_free(Error* self) {
    if (self != NULL && self->dynamic) {
        crow_gpa_free(&crowc_gpa, self);
    }
}
#endif

#ifndef CROW_ARRAY_ARRAY_GPA_BUCKET_9_HELPERS
#define CROW_ARRAY_ARRAY_GPA_BUCKET_9_HELPERS
Array_gpa_Bucket_9 Array_gpa_Bucket_9__create(Array_gpa_Bucket_9 i) {
    Array_gpa_Bucket_9 instance = i;
    return instance;
}
size_t Array_gpa_Bucket_9_length(Array_gpa_Bucket_9 i) {
    return i.capacity;
}
#endif

void gpa_test_initializer(void) {
    static bool initialized = false;
    if (initialized) {
        return;
    }
    initialized = true;
}

int main(void) {
    crow_gpa_init(&crowc_gpa);
    c_initializer();
    gpa_initializer();
    io_initializer();
    gpa_test_initializer();
    gpa_test_main();
    crow_gpa_deinit(&crowc_gpa);
    return 0;
}

#endif
