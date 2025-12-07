

import sys
import random
from typing import Tuple

import numpy as np
from PIL import Image


def load_and_binarize_image(input_path: str, threshold: int = 128) -> np.ndarray:

    img = Image.open(input_path).convert("L")
    arr = np.array(img, dtype=np.uint8)
    bin_arr = (arr > threshold).astype(np.uint8)

    return bin_arr


def generate_2x2_patterns() -> Tuple[np.ndarray, np.ndarray]:

    pattern_A = np.array(
        [
            [0,   255],
            [255, 0]
        ],
        dtype=np.uint8
    )


    pattern_B = np.array(
        [
            [255, 0],
            [0,   255]
        ],
        dtype=np.uint8

    )

    return pattern_A, pattern_B


def visual_crypto_2of2(binary_image: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:


    h, w = binary_image.shape
    out_h, out_w = h * 2, w * 2
    share1 = np.ones((out_h, out_w), dtype=np.uint8) * 255
    share2 = np.ones((out_h, out_w), dtype=np.uint8) * 255
    pattern_A, pattern_B = generate_2x2_patterns()

    for i in range(h):
        for j in range(w):
            pixel_is_white = (binary_image[i, j] == 1)

            if random.random() < 0.5:
                p1, p2 = pattern_A, pattern_B
            else:
                p1, p2 = pattern_B, pattern_A

            if pixel_is_white:

                block1, block2 = p1, p2
            else:

                block1, block2 = p1, p1


            share1[2 * i:2 * i + 2, 2 * j:2 * j + 2] = block1
            share2[2 * i:2 * i + 2, 2 * j:2 * j + 2] = block2

    return share1, share2


def save_shares(share1: np.ndarray, share2: np.ndarray,
                path1: str, path2: str) -> None:

    img1 = Image.fromarray(share1, mode="L") 
    img2 = Image.fromarray(share2, mode="L")

    img1.save(path1)
    img2.save(path2)


def overlay_shares(share1: np.ndarray, share2: np.ndarray) -> np.ndarray:

    assert share1.shape == share2.shape, "Дяловете трябва да са с еднакъв размер!"


    overlay = np.minimum(share1, share2)
    return overlay


def main():

    if len(sys.argv) < 4:
        print("Употреба:")
        print("  python visual_crypto_2of2.py input.png share1.png share2.png [overlay.png]")
        sys.exit(1)

    input_path = sys.argv[1]
    share1_path = sys.argv[2]
    share2_path = sys.argv[3]
    overlay_path = sys.argv[4] if len(sys.argv) >= 5 else "overlay.png"


    binary = load_and_binarize_image(input_path, threshold=128)


    s1, s2 = visual_crypto_2of2(binary)


    save_shares(s1, s2, share1_path, share2_path)
    print(f"Генерирани дялове: {share1_path}, {share2_path}")


    overlay = overlay_shares(s1, s2)
    Image.fromarray(overlay, mode="L").save(overlay_path)
    print(f"Наслагване (декриптирано изображение): {overlay_path}")


if __name__ == "__main__":
    main()

