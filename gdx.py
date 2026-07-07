import pygame
import os
import pickle

current_path=os.path.dirname(__file__)
image_path=os.path.join(current_path,"assets","images")

def load_atlas(atlas_file, atlas_name, scale=(1,1)):
    cache = {}

    if not os.path.isfile(f"{atlas_file}.cache"):
        with open(atlas_file, encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip()]

        current_texture = None

        i = 0
        while i < len(lines):
            line = lines[i]

            if line.endswith(".png"):
                current_texture = pygame.image.load(os.path.join(image_path,line)).convert_alpha()

                i += 1
                continue

            if line == atlas_name :
                index = int(lines[i + 1].split(":")[1])

                bounds = tuple(
                    map(int,
                        lines[i + 2].split(":")[1].split(","))
                )

                x, y, w, h = bounds

                surf = pygame.transform.smoothscale(current_texture.subsurface(
                    pygame.Rect(x, y, w, h)
                ),(w*scale[0],h*scale[1]))
                cache[index] = (
                    pygame.image.tobytes(surf, "RGBA"),
                    surf.get_size()
                )

                i += 3
                continue

            i += 1

        with open(f"{atlas_file}.cache", "wb") as f:
            pickle.dump(cache, f)
    else:
        print(f"using cache for {atlas_file}...")

    with open(f"{atlas_file}.cache", "rb") as f:
        cache = pickle.load(f)

    frames = {}
    for index, (data, size) in cache.items():
        frames[index] = pygame.image.frombytes(
            data,
            size,
            "RGBA"
        ).convert_alpha()

    return frames

# contrast A (
#     typeof(it) == int|float and
#     10 > valueof(it) and valueof(it) >= 0
# );
# contrast B (
#     typeof(it) == int and
#     valueof(it) >= 0
# );

# var A a = 5; # 0~10
# var B b = 7;
# a = b; # error: contrast 'A' violated: 10 > valueof(it) == false

# 변수선언
#   var a
# 변수정의
#   set a 10 | set a function() ... end
# 함수호출
#   call(a,1+1,2+1,call(b))
#   call a (1 + 1) (2 + 1) (call b)
# 연산

# 값

# 함수선언
#   function main() end
# 함수정의
#   function main() ... end
# 함수호출
#   main()
# 변수선언
#   local a
# 변수정의
#   local a = 10
# 연산
#   10+10, 10*2, 10^2, a*3, ...
# 값
#   123, "123", main, ...
