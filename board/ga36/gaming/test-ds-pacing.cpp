#define GA36_TEST_POLICY
#include "ga36-ds.h"
#include <assert.h>
int main(){
    DsPacing p={};
    for(int i=0;i<180;i++)assert(!p.decide(16667,false,true));
    assert(p.decide(16000,true,false));
    assert(p.decide(16000,true,false));
    assert(!p.decide(16000,true,false));
    p=DsPacing();
    int count=0;
    for(int i=0;i<60;i++)count+=p.decide(24500,false,false);
    assert(count==6 && p.cooldown>0);
    DsPacing q={};
    int benefited=0;
    for(int i=0;i<120;i++)benefited+=q.decide(q.previousSkip?11500:22000,false,false);
    assert(q.knownGain && benefited>10 && !q.cooldown);
    printf("PASS useful skips %d and ineffective skips suppressed\n",benefited);
    assert(!p.decide(500000,true,false));
    for(int i=0;i<60;i++)assert(!p.decide(14500,false,true));
    printf("PASS no fixed skips at 60 Hz, %d/60 simulated late frames skipped, recovery\n",count);
}
