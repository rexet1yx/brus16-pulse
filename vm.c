#include "vm.h"

enum Register { X, SPEED, SCORE, PRESS, RESTART };
enum Label { PLAY, MOVE, MISS, LEFT, RIGHT, WIN, COUNT };
enum Op { SET_OP, ADD_OP, PLUS_OP, NEG_OP, EQ, LT, GT, JUMP, MARK, YIELD };
typedef struct { int op, reg, value, target; } Instruction;

/* The C preprocessor encodes the script into fixed-size instructions. */
#define SET(r,n)      {SET_OP,r,n,0},
#define ADD(r,n)      {ADD_OP,r,n,0},
#define PLUS(r,s)     {PLUS_OP,r,s,0},
#define NEG(r)        {NEG_OP,r,0,0},
#define IF_EQ(r,n,l)  {EQ,r,n,l},
#define IF_LT(r,n,l)  {LT,r,n,l},
#define IF_GT(r,n,l)  {GT,r,n,l},
#define GO(l)         {JUMP,0,0,l},
#define LABEL(l)      {MARK,0,0,l},
#define FRAME()       {YIELD,0,0,0},
static const Instruction program[] = {
#include "game.inc"
};
enum { SIZE = sizeof program / sizeof program[0] };
static int r[5], pc, labels[COUNT], previous;
int position(void) { return r[X]; }
int points(void) { return r[SCORE]; }
int bits(void) { return sizeof(void*) * 8; }

int frame(int action, int restart) {
    if (pc == 0) {
        for (int i=0; i<SIZE; ++i)
            if (program[i].op == MARK) labels[program[i].target] = i+1;
    }
    r[PRESS] = action && !previous;
    r[RESTART] = restart;
    previous = action;
    /* Stop a broken script instead of locking the host. */
    for (int steps=0; steps<128 && pc<SIZE; ++steps) {
        Instruction ins = program[pc++];
        int *a = &r[ins.reg], b = ins.value;
        int target = labels[ins.target];
        switch (ins.op) {
            case SET_OP: *a = b; break;
            case ADD_OP: *a += b; break;
            case PLUS_OP: *a += r[b]; break;
            case NEG_OP: *a = -*a; break;
            case EQ: if (*a == b) pc = target; break;
            case LT: if (*a < b) pc = target; break;
            case GT: if (*a > b) pc = target; break;
            case JUMP: pc = target; break;
            case MARK: break;
            case YIELD: return 1;
            default: return 0;
        }
    }
    return 0;
}
