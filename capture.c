#include "libretro.h"
#include <stdlib.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int frame,keys;
static unsigned surface_pages;
static FILE *out;
static bool env(unsigned cmd,void *data){
 if(cmd==RETRO_ENVIRONMENT_SET_PIXEL_FORMAT)return *(int*)data==RETRO_PIXEL_FORMAT_XRGB8888;
 if(cmd==RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY||cmd==RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY){*(const char**)data="test-system";return true;}
 if(cmd==RETRO_ENVIRONMENT_GET_VARIABLE){
  struct retro_variable *v=data;
  if(!strcmp(v->key,"geolith_palette")){v->value="resnet";return true;}
  if(!strcmp(v->key,"geolith_sprlimit")){v->value="96";return true;}
  if(strstr(v->key,"overscan_l")||strstr(v->key,"overscan_r")){v->value="0";return true;}
 }
 return false;
}
static void video(const void *p,unsigned w,unsigned h,size_t pitch){
 if(!frame)fprintf(stderr,"%ux%u\n",w,h);
 if(p)for(int y=0;y<h;y++)fwrite((char*)p+y*pitch,4,w,out);
}
static void poll(void){}
static int16_t input(unsigned port,unsigned dev,unsigned idx,unsigned id){return port<2 && id<15 && (keys&(1<<(port*16+id)))?1:0;}
static size_t audio(const int16_t*d,size_t n){return n;}
static void sample(int16_t l,int16_t r){}
int main(int argc,char **argv){
 if(argc<3)return 1;
 out=fopen(argv[1],"wb");if(!out)return 2;
 retro_set_environment(env);retro_set_video_refresh(video);retro_set_audio_sample_batch(audio);
 retro_set_audio_sample(sample);retro_set_input_poll(poll);retro_set_input_state(input);
 retro_init();struct retro_game_info game={.path="IonMaze.neo"};
 if(!retro_load_game(&game))return 3;
 struct retro_system_av_info av;retro_get_system_av_info(&av);fprintf(stderr,"fps %.8f\n",av.timing.fps);
 for(int i=2;i<argc;i++){int n=0;if(sscanf(argv[i],"%d,%d",&n,&keys)!=2)return 4;
 int timed=n<0;if(timed)n=-n;
 while(n>0){
    unsigned char *state=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);
    int old=state[7];
    retro_run();
    frame++;
    if (timed || state[7]!=old) n--;
    if(frame>12000)return 5;
    unsigned char *r=retro_get_memory_data(RETRO_MEMORY_SYSTEM_RAM);
    unsigned short *v=retro_get_memory_data(RETRO_MEMORY_VIDEO_RAM);
    int active=0,ceiling=0,floorCount=0,deck=0;
    if(v)for(int i=1;i<=160;i++){
        if(v[0x8200+i]==0xf80e && v[0x8000+i]==0x03ff && v[0x8400+i]==((i-1)%80)*512){
            active++;
            for(int n=0;n<14;n++){
                int attr=v[i*64+n*2+1];
                int page=(attr>>4)&15;
                if(page<2)continue;
                int band=n<7?n:13-n;
                const int first[]={2,5,9,13,14,15},last[]={4,8,12,13,14,15};
                if(band>=6 || page<first[band] || page>last[band])return 6;
                surface_pages|=1u<<page;
                if((attr&0xff0f)==0xe000)ceiling++;
                if((attr&0xff0f)==0xe102)floorCount++;
                if((attr&0xff0f)==0xe202)deck++;
            }
        }
    }
    int gun=0,pose=-1,peak=0,drone=-1,lines[225]={0};
    if(v)for(int i=161;i<=260;i++){
        int scb=v[0x8200+i],rows=scb&63;
        if(!rows)continue;
        if(i>=177){gun++;pose=(i-177)/6;}
        if(i==167)drone=v[i*64];
        int y=(496-(scb>>7))&511,stop=y+16*rows;
        if(y<224){lines[y]++;if(stop<224)lines[stop]--;}
    }
    for(int i=0,n=0;i<224;i++){
        n+=lines[i]; if(n>peak)peak=n;
    }
    int actors=0;
    if(v)for(int i=161;i<=176;i++)if(v[0x8200+i]&63)actors++;
    fprintf(stderr,"%d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d\n",frame,r[0]*256+r[1],r[2]*256+r[3],r[5],r[0xc01],r[0xc03],r[0xc05],r[0xc19],r[0xc1b],r[0xc27],r[0xc2f],r[0xc29],r[7], (r[0xc40]*256+r[0xc41])>>7,(r[0xc42]*256+r[0xc43])>>7,(r[0xc44]*256+r[0xc45])>>7,(r[0xc46]*256+r[0xc47])>>7,r[0xc49],active,r[0xc71],r[0xc81],r[0xc9d],r[0xc9a]*256+r[0xc9b],actors,gun,pose,active+peak,drone,r[0xc21],ceiling,floorCount,deck);
 }
 }
 keys=0; retro_run(); /* Display the last bank selected in VBlank. */
 retro_unload_game();retro_deinit();fclose(out);
 if(getenv("ION_CHECK_PAGES") && surface_pages!=0xfffc)return 7;
}
