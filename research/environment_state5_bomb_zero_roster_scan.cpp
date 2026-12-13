#include <stdint.h>
extern "C" void Func80031FBCState5BombZeroRosterScan(void *environment,uint32_t object_index,void *object,void *spawned_effect) {
 uint8_t *game=reinterpret_cast<uint8_t *>(static_cast<uintptr_t>(*reinterpret_cast<volatile uint32_t *>(0x801A5B44u)));
 uint8_t object_id=*reinterpret_cast<uint8_t *>(static_cast<uint8_t *>(object)+0x1BA5);
 uint32_t sound_id=static_cast<uint32_t>(object_id)*0xB400u+0x520u;
 using Play=void (*)(uint32_t,float);
 reinterpret_cast<Play>(0x80043BD0u)(static_cast<uint32_t>(reinterpret_cast<uintptr_t>(game))+sound_id,*reinterpret_cast<volatile float *>(0x800F37D4u));
 using Change=void (*)(void *,uint32_t,uint32_t,uint32_t);
 reinterpret_cast<Change>(0x80030E64u)(environment,object_index,8,0);
 uint8_t player_count=*reinterpret_cast<volatile uint8_t *>(game+0x2D874);
 using Spawn=void (*)(void *,void *,uint32_t,uint32_t,uint32_t,float,float);
 Spawn spawn=reinterpret_cast<Spawn>(0x8003BEC4u);
 float scale=*reinterpret_cast<volatile float *>(0x800F37D4u);
 float depth=*reinterpret_cast<volatile float *>(0x800F37DCu);
 for(uint32_t i=0;i<player_count;++i) {
  uint8_t *player=game+0x520+i*0xB400;
  if(i!=object_id && *reinterpret_cast<volatile uint32_t *>(player+0xB388)!=0)
   spawn(player+0x93C,spawned_effect,1,0,0,scale,depth);
 }
}

