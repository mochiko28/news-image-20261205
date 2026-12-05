"""Convert librsvg's truecolor PNG to an 8-bit indexed PNG without dithering."""

import zlib
from collections import Counter
from heapq import heappop, heappush
from math import isqrt
from struct import pack, unpack_from


SIGNATURE = b"\x89PNG\r\n\x1a\n"
CHANNEL_WEIGHTS = (1, 1, 1, 4)
MAX_COLORS = 256


def paeth(left, above, corner):
    pa, pb, pc = abs(above - corner), abs(left - corner), abs(left + above - 2 * corner)
    if pa <= pb and pa <= pc:
        return left
    return above if pb <= pc else corner


def read_truecolor(png):
    if not png.startswith(SIGNATURE):
        raise ValueError("Missing PNG signature")
    width, height, depth, kind, compression, filtering, interlace = unpack_from(">IIBBBBB", png, 16)
    if depth != 8 or kind not in (2, 6) or (compression, filtering, interlace) != (0, 0, 0):
        raise ValueError("Expected a non-interlaced 8-bit RGB or RGBA PNG")

    chunks = []
    offset = len(SIGNATURE)
    while offset < len(png):
        length, name = unpack_from(">I4s", png, offset)
        if name == b"IDAT":
            chunks.append(png[offset + 8:offset + 8 + length])
        offset += 12 + length
    scanlines = zlib.decompress(b"".join(chunks))
    channels = 3 if kind == 2 else 4
    stride = width * channels
    if len(scanlines) != height * (stride + 1):
        raise ValueError("Unexpected PNG scanline length")

    pixels = bytearray()
    above = bytes(stride)
    for offset in range(0, len(scanlines), stride + 1):
        method = scanlines[offset]
        row = bytearray(scanlines[offset + 1:offset + stride + 1])
        if method == 1:
            for i in range(channels, stride):
                row[i] = (row[i] + row[i - channels]) & 255
        elif method == 2:
            row = bytearray((value + prior) & 255 for value, prior in zip(row, above))
        elif method in (3, 4):
            for i in range(stride):
                left, corner = (row[i - channels], above[i - channels]) if i >= channels else (0, 0)
                predictor = (left + above[i]) // 2 if method == 3 else paeth(left, above[i], corner)
                row[i] = (row[i] + predictor) & 255
        elif method != 0:
            raise ValueError(f"Unknown PNG filter {method}")
        pixels.extend(row)
        above = row
    return width, height, channels, pixels


def split_bucket(bucket, axes):
    """Find the split with the largest reduction in weighted color variance."""
    total = sum(weight for _, weight in bucket)
    best_gain, best_split = 0, None
    for axis in axes:
        ordered = sorted(bucket, key=lambda item: (item[0][axis], item[0]))
        full_sum = sum(color[axis] * weight for color, weight in ordered)
        left_sum = left_weight = 0
        for i, (color, weight) in enumerate(ordered[:-1], 1):
            left_weight += weight
            left_sum += color[axis] * weight
            if color[axis] == ordered[i][0][axis]:
                continue
            delta = left_sum * total - full_sum * left_weight
            gain = CHANNEL_WEIGHTS[axis] * delta ** 2 / (total * left_weight * (total - left_weight))
            if gain > best_gain:
                best_gain, best_split = gain, (ordered, i)
    return best_gain, best_split


def centroid(bucket, axes):
    total = sum(weight for _, weight in bucket)
    return tuple((sum(color[axis] * weight for color, weight in bucket) + total // 2) // total for axis in axes)


def initial_palette(histogram, weights, axes):
    # Keep frequent flat fills exact, then allocate the remaining colors among the gradients and edges.
    ranked = sorted(histogram, key=lambda color: (-histogram[color], color))
    locked = [color for color in ranked[:64] if histogram[color] >= 384]
    bucket = [(color, weights[color]) for color in ranked[len(locked):]]
    pending = []
    leaves = []

    def queue(bucket):
        gain, split = split_bucket(bucket, axes)
        if split is None:
            leaves.append(bucket)
        else:
            heappush(pending, (-gain, bucket[0][0], split))

    queue(bucket)
    while pending and len(locked) + len(leaves) + len(pending) < MAX_COLORS:
        _, _, (ordered, i) = heappop(pending)
        queue(ordered[:i])
        queue(ordered[i:])
    leaves.extend(ordered for _, _, (ordered, _) in pending)
    return locked + [centroid(bucket, axes) for bucket in leaves], len(locked)


def nearest_colors(colors, palette, axes):
    """Find exact nearest palette entries with a k-d tree. Ties keep the lower index."""
    def tree(indices, depth):
        if not indices:
            return None
        axis = depth % len(axes)
        indices.sort(key=lambda i: (palette[i][axis], i))
        middle = len(indices) // 2
        i = indices[middle]
        return i, palette[i], axis, tree(indices[:middle], depth + 1), tree(indices[middle + 1:], depth + 1)

    def search(node, color, best):
        if node is None:
            return best
        i, center, axis, left, right = node
        delta = color[axis] - center[axis]
        near, far = (left, right) if delta < 0 else (right, left)
        distance = sum(weight * (a - b) ** 2 for weight, a, b in zip(CHANNEL_WEIGHTS, color, center))
        best = search(near, color, min(best, (distance, i)))
        if delta ** 2 * CHANNEL_WEIGHTS[axis] <= best[0]:
            best = search(far, color, best)
        return best

    root = tree(list(range(len(palette))), 0)
    exact = {color: i for i, color in reversed(list(enumerate(palette)))}
    return {color: exact[color] if color in exact else search(root, color, (float("inf"), 0))[1] for color in colors}


def quantize(pixels, channels):
    colors = list(zip(*(pixels[i::channels] for i in range(channels))))
    histogram = Counter(colors)
    if len(histogram) <= MAX_COLORS:
        palette = sorted(histogram)
        indices = {color: i for i, color in enumerate(palette)}
    else:
        axes = range(channels)
        # Temper pixel frequency so large flat areas do not starve smaller details of shades.
        weights = {color: isqrt(count) for color, count in histogram.items()}
        palette, locked = initial_palette(histogram, weights, axes)
        for _ in range(3):
            buckets = [[] for _ in palette]
            for color, i in nearest_colors(histogram, palette, axes).items():
                buckets[i].append((color, weights[color]))
            for i in range(locked, len(palette)):
                if buckets[i]:
                    palette[i] = centroid(buckets[i], axes)
        palette = list(dict.fromkeys(palette))
        indices = nearest_colors(histogram, palette, axes)
    return palette, bytes(map(indices.__getitem__, colors))


def chunk(name, payload):
    return pack(">I", len(payload)) + name + payload + pack(">I", zlib.crc32(name + payload))


def encode_indexed(width, height, palette, indices):
    header = pack(">IIBBBBB", width, height, 8, 3, 0, 0, 0)
    rgb = bytes(channel for color in palette for channel in color[:3])
    alpha = bytes(color[3] for color in palette if len(color) == 4).rstrip(b"\xff")
    scanlines = b"".join(b"\0" + indices[offset:offset + width] for offset in range(0, len(indices), width))
    # Filter 0 keeps repeated index runs intact. An 8 KiB window and smaller blocks compressed this page best.
    encoder = zlib.compressobj(level=9, wbits=13, memLevel=6)
    compressed = encoder.compress(scanlines) + encoder.flush()
    return (SIGNATURE + chunk(b"IHDR", header) + chunk(b"PLTE", rgb)
            + (chunk(b"tRNS", alpha) if alpha else b"")
            + chunk(b"IDAT", compressed) + chunk(b"IEND", b""))


def indexed_png(png):
    width, height, channels, pixels = read_truecolor(png)
    palette, indices = quantize(pixels, channels)
    return encode_indexed(width, height, palette, indices)
