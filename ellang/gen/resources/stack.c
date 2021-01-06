#include <stdlib.h>
#include <string.h>

// node of the linked list that is used in stack.
struct node {
        void *data;
        struct node *next;
};

struct stack {
        struct node *top;
};

// stack_create creates a new stack and set its top to NULL.
struct stack *stack_create(void)
{
	struct stack *ret;

	ret = malloc(sizeof(struct stack));
	ret->top = NULL;

	return ret;
}

// stack_push pushes the given data into the stack and extends its linked list.
// it copies the given data to it needs to have the size of the data.
void stack_push(struct stack *stack, const void *source, size_t type_size)
{
	struct node *new_node;

  // create a new linked list node
	new_node = malloc(sizeof(struct node));
	new_node->data = malloc(type_size);
	new_node->next = NULL;

  // copy data from source
	memcpy(new_node->data, source, type_size);

  // push the copied data into the stack
	new_node->next = stack->top;
	stack->top = new_node;
}

// stack_pop pops data from the top of the stack. it also removes the node from the linked list.
// to prevent any leaks it frees the linked list node and fill the user given memory so you need
// to allocate the memory before calling this function.
// if you pass NULL to this function it only removes the top node.
void stack_pop(struct stack *stack, void *sink, size_t type_size)
{
	struct node *old_node;

	// pop old node from top of given stack
	old_node = stack->top;
	stack->top = stack->top->next;

	// write data into sink if it exists
	if (sink) {
		memcpy(sink, old_node->data, type_size);
	}

	free(old_node);
}

void stack_seek(struct stack *stack, int location, void *sink, size_t type_size)
{
	struct node *current;
	int i;

	/* seek and find :) */
	current = stack->top;
	for (i = 0; i < location && current->next; i++)
		current = current->next;

	/* Write data into sink */
	if (sink) {
		memcpy(sink, current->data, type_size);
	}
}
