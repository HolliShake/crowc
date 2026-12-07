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