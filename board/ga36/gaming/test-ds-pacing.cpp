#define GA36_TEST_POLICY
#include "ga36-ds.h"
#include <assert.h>
int main(){
    for(int n=0;n<=3;n++){
        DsPacing p={};
        for(int i=0;i<600;i++)
            assert(p.decide(i?50000:0,true,false,n)==(i%(n+1)!=0));
    }
    DsPacing p={};
    for(int i=0;i<180;i++)assert(!p.decide(16667,false,true));
    assert(p.decide(16000,true,false));
    assert(!p.decide(16000,true,false));
    int count=0;
    for(int i=0;i<60;i++){
        count+=p.decide(60000,false,false);
        assert(p.consecutive<=3);
    }
    assert(count>=40);
    for(int i=0;i<10;i++)p.decide(5000,false,true);
    assert(!p.decide(16667,false,true));
    assert(!p.decide(500000,true,false));
    puts("PASS fixed, adaptive, recovery and stall reset");
}
