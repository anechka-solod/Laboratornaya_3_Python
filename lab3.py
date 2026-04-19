#процент ии: 80%
import os
from PIL import Image

def load_keys(path):
    with open(path, 'r', encoding='utf-8-sig') as f:
        return [tuple(map(int, line.strip('()\n').split(','))) for line in f if line.strip()]

#декодирование по байту синего канала
def decode_full_blue(img_path, keys):
    img = Image.open(img_path).convert('RGB')
    px = img.load()
    return ''.join(chr(px[x, y][2]) for x, y in keys 
                   if x < img.width and y < img.height and px[x, y][2] != 0)

#декодер b0-R, b0-B 0-ые биты байтов отвечающих за красный и синий цвет
def decode(img_path, keys):
    img = Image.open(img_path).convert('RGB')
    px = img.load()
    bits = []
    for x, y in keys:
        if x < img.width and y < img.height:
            r, _, b = px[x, y]  #зелёный канал не нужен, заменяем на _
            bits.extend([r & 1, b & 1])
    
    #собираем байты из битов
    result = []
    for i in range(0, len(bits), 8):
        byte = int(''.join(str(b) for b in bits[i:i+8]), 2)
        if byte == 0: break
        result.append(chr(byte))
    return ''.join(result)

#кодирование
def encode(img_path, keys, text, out_path):
    img = Image.open(img_path).convert('RGB')
    px = img.load()
    
    # Текст → биты
    bits = [(b >> i) & 1 for b in text.encode() + b'\x00' for i in range(7, -1, -1)]
    
    debug = []  # храним кортежи: (номер, координаты, было, стало, внедрённые биты)
    bit_idx = 0
    
    for x, y in keys:
        if bit_idx >= len(bits) or x >= img.width or y >= img.height:
            break
        r, g, b = px[x, y]
        orig = (r, g, b)
        new_bits = []
        
        # Внедряем биты в R и B каналы
        for channel in ['r', 'b']:
            if bit_idx < len(bits):
                if channel == 'r':
                    r = (r & 0xFE) | bits[bit_idx]
                else:
                    b = (b & 0xFE) | bits[bit_idx]
                new_bits.append(bits[bit_idx])
                bit_idx += 1
        
        px[x, y] = (r, g, b)
        
        #Сохраняем для отладки только первые 4 пикселя
        if len(debug) < 4:
            debug.append((len(debug)+1, (x, y), orig, (r, g, b), new_bits))

    # Вывод отладки
    print(f"\na. Биты '{text[0]}': {sum((d[4] for d in debug), [])[:8]}")
    print("b. Исходные пиксели:")
    for num, (x, y), orig, _, _ in debug:
        print(f"   Пиксель {num} ({x}, {y}) -> R={orig[0]}, G={orig[1]}, B={orig[2]}")
    print("c. Изменённые пиксели:")
    for num, (x, y), _, mod, _ in debug:
        print(f"   Пиксель {num} ({x:}, {y}) -> R={mod[0]}, G={mod[1]}, B={mod[2]}")
    
    img.save(out_path)

def main():
    d = os.path.dirname(os.path.abspath(__file__))
    keys = load_keys(f"{d}/keys28.txt")
    
    #декодирование
    print("Зашифрованный текст:", repr(decode_full_blue(f"{d}/new28.png", keys)))
    
    #кодирование
    secret = "Laba 3 python"
    out = f"{d}/new28_encoded.png"
    encode(f"{d}/new28.png", keys, secret, out)
    
    #проверка
    print(f"\nПроверка: '{decode(out, keys)}'")

if __name__ == "__main__":
    main()