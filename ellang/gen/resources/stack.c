#include <stdlib.h>
#include <string.h>

const size_t segment_size = 10 * 1024;

// node of the linked list that is used in stack.
struct node {
  void *data;
  struct node *next;
};

struct stack {
  struct node *top;

  // stack segment with segment_size (10KB)
  char segment[segment_size];
  // stack pointer
  size_t sp;
};

// stack_create creates a new stack and set its top to 0.
struct stack stack_create(void)
{
  struct stack st = { .sp = 0, .segment = {0} };

  return st;
}

// stack_push pushes the given data into the stack and change its top,
// please note that the stack segment is limited.
// it copies the given data to it needs to have the size of the data.
void stack_push(struct stack *stack, const void *source, size_t type_size)
{
  if (stack->sp + type_size > segment_size) {
    return;
  }

  // copy data from source to stack
  int i;
  for (i = 0; i < type_size; i++) {
    stack->segment[stack->sp] = ((const char *) source)[i];
    stack->sp++;
  }
}

// stack_pop pops data from the top of the stack.
// to prevent any leaks it fills the user given memory so you need
// to allocate the memory before calling this function.
void stack_pop(struct stack *stack, void *sink, size_t type_size)
{
  stack->sp = stack->sp - type_size;

  // copy data from stack to sink
  int i;
  for (i = 0; i < type_size; i++) {
    ((char *) sink)[i] = stack->segment[stack->sp + i]
  }

}
