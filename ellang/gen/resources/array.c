#include <stddef.h>

#define segment_size 10 * 1024

struct arrays {
  // arrays segment with segment_size (10KB)
  char segment[segment_size];
  // head shows the first free byte
  size_t head;
};

// arrays_create creates a new arrays segment and sets head to zero.
struct arrays arrays_create(void)
{
  struct arrays arr = { .segment = {0}, .head = 0 };

  return arr;
}

// defines an array in the arrays segment.
// the size is in the byte and is stored behind array.
void *define(struct arrays *arrays, size_t size) {
  if (arrays->head + size + sizeof(size_t) >= segment_size) {
    return NULL;
  }

  void *ptr = &arrays->segment[arrays->head + sizeof(size_t)];

  int i;
  for (i = 0; i < sizeof(size_t); i++) {
    arrays->segment[arrays->head] = ((const char *) &size)[i];
    arrays->head++;
  }

  arrays->head = arrays->head + size;

  return ptr;
}

// extract the size of given array.
size_t len(const void *ptr, size_t type_size) {
  size_t size;

  int i;
  for (i = 0; i < sizeof(size_t); i++) {
    ((char *) &size)[i] = *((const char*) ptr - sizeof(size_t) + i);
  }

  return size / type_size;
}
