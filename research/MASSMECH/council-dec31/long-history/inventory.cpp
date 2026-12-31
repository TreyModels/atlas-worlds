#include <zlib.h>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <string>
#include <vector>
#include <set>
#include <map>
#include <filesystem>
using namespace std;
vector<string> columns(char *line){
    vector<string> result;
    char *s=strtok(line,",\r\n");
    while(s){result.emplace_back(s);s=strtok(nullptr,",\r\n");}
    return result;
}
int main(int argc,char**argv){
    set<string> codes;
    string k;
    while(cin>>k) codes.insert(k);
    cout<<"file,rows,national_values,first,last,countries,pre1998,pre1998_countries,header_fields\n";
    map<string,int> f;
    for(auto& item:filesystem::directory_iterator(argv[1])){
        string name=item.path().filename().string();
        if(name.find("_A.csv.gz")==string::npos)continue;
        gzFile z=gzopen(item.path().c_str(),"rb");
        if(!z) return 1;
        gzbuffer(z,131072);
        char buf[4096];
        if(!gzgets(z,buf,sizeof(buf)))return 2;
        vector<string> h=columns(buf);
        int ci=find(h.begin(),h.end(),"ref_area")-h.begin();
        int ti=find(h.begin(),h.end(),"time")-h.begin();
        int vi=find(h.begin(),h.end(),"obs_value")-h.begin();
        if(ci>=h.size()||ti>=h.size()||vi>=h.size())return 3;
        int start=9999,end=0,n=0,early=0,total=0;
        set<string> seen,pre;
        while(gzgets(z,buf,sizeof(buf))){
            ++total;
            char* ptr=buf;
            char* code=nullptr;
            int year=0;
            bool valid=false;
            for(int i=0;i<=max({ci,ti,vi});++i){
                if(i==ci)code=ptr;
                if(i==ti)year=atoi(ptr);
                if(i==vi)valid=(*ptr!=','&&*ptr!='\n'&&*ptr!='\r'&&*ptr!=0);
                char* next=strchr(ptr,',');
                if(!next)break;
                *next=0;ptr=next+1;
            }
            if(!valid||!code||year<1||year>2100||!codes.count(code))continue;
            n++;seen.insert(code);
            start=min(start,year);end=max(end,year);
            if(year<1998){++early;pre.insert(code);}
        }
        if(gzclose(z)!=Z_OK)return 4;
        cout<<name<<","<<total<<","<<n<<",";
        if(n) cout<<start<<","<<end;else cout<<",";
        cout<<","<<seen.size()<<","<<early<<","<<pre.size()<<","<<h.size()<<"\n";
    }
}
