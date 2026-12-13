#include "types.h"

extern "C" void PSR_ClipAndAddObjectToRenderList(void *render_list, void *object,
                                                   void *matrix, u32 flags);

// Forward projected-shadow receivers through the same clipping and insertion path.
extern "C" void PSR_ClipAndAddObjectToRenderListAsProjectedShadowReceiver(
        void *render_list, void *object, void *matrix, u32 flags) {
    PSR_ClipAndAddObjectToRenderList(render_list, object, matrix, flags);
}
