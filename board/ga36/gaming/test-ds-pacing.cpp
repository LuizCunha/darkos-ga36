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
    for(int i=0;i<180;i++)assert(!p.decide(60000,true,false));
    assert(!p.decide(500000,true,false,3));
    puts("PASS fixed profiles and no default skips");
}
