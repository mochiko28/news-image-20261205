"""Convert librsvg's truecolor PNG to an 8-bit indexed PNG without dithering."""

import zlib
from collections import Counter
from heapq import heappop, heappush
from itertools import combinations
from math import isqrt, sqrt
from struct import iter_unpack, pack, unpack_from


SIGNATURE = b"\x89PNG\r\n\x1a\n"
CHANNEL_WEIGHTS = (1, 1, 1, 4)
MAX_COLORS = 256

# Preserve the v7l colors when the briefs change.
ISSUE_PALETTE = tuple(iter_unpack("3B", bytes.fromhex(
    "faf5e8fff9ec18232d14181feee3d129343e101419172e45d8e8cfe8ba8c2e2e4545455c8ca3a3ba8c736b9aac9b352f"
    "2e455cd1a373455c733d6e853b546fd1a38c73737310283ed7e8ef738c73d18c5c73455ca3a3a3e8a373ffd495d18c8c"
    "45735c5c455c2e5c7369466fbdc8bc2e2e5c233e4a738ca3455c8c452e5c8c5c5ca37373e9e0d0ba735c5c5c5c6e817e"
    "d18c73455c5c5c737345738ca3baa3ffd18ca35c8cb4b49ea3baba4545738c5c73883f4773a3a3a8bcc1734545a8d6db"
    "719d8354667d7481894d535d696c6d5d7282bfb89c375285b0947278bebd8889837f85875d4a43b98a5ace7f58ecbb60"
    "c49069bc787059647067806a355f5df4efe3f7bc87cac5badebb862a4372775e81d8d4ca1c2025575554fce3a35b8a9a"
    "515969c3a680a5aeae313539d4ada2e6c19a797876a6a39cdccea82e6c67ae7452daa776a37c5b235e5d83664f9c595f"
    "917c6d8477644578727f807d9b9f90a25f70e09f44c78f845f778d383a3ed0b586c39b72374047e9976c92728db0ada9"
    "fdf2d6cc665e9f9e976164646794a1d78f3d6d7481929797cdc3a46d6fa5b1b4b54c4b49f7ca71715775a9aba4764827"
    "374752838c922334459eccd1c3c0b8d0e3e4435e69c1beacede8dd818bbf598d7ca18d70a34c41e3a48798958d9c5d2b"
    "bbcfb520272ee8794456659af7d09f1a315e83688a27485d405b43e5e1d783ad97bcdfde94b7b9845041979fa2aeaa9c"
    "b4a288eb655e756e5e9b8198b37a832d4b36bbbab4555c5f905e47ac5a49f8cd8b00172e825e6b1c4f52e58a5e2a2c30"
    "354b65725064745b4ab5a0788395a0357b71b28e89cfccc46359517682b6ccddc4cb8239dedbd2414d589dad9c3d3334"
    "1b243c181845d6d0bb704e3e383c576aa4965b725ddcbdb177a3af82adb44d515342484dcb9e5fe6ab55feebb4b47135"
    "6c84964d7c91262e37812a48e6d8c5e3cfb69cc6bfb3605a91b79eadc2a42f3f4b4e64507ec9a7d0d4d3b7b4acbbcdd2"
    "6f625a4f3e3a9f6a4d8f745beddfb04142438e8b719f4139f1ba73438d7decc88d8ea6b58f8f8ac09b9995485f879e88"
)))

# Each entry is the color that v8t's palette compaction emitted for the
# corresponding ISSUE_PALETTE entry. Reuse it so changes in one panel do
# not recolor pixels elsewhere on the page.
ISSUE_OUTPUT_PALETTE = tuple(iter_unpack("3B", bytes.fromhex(
    "faf5e8fff9ec18232d14181feee3d129343e14181f172e45d8e8cfe8ba8c2e2e4545455c8ca3a3ba8c736b9aac9b3630"
    "2e455cd1a373455c733d6e85455c73d1a38c73737310283ed7e8ef738c73d18c5c73455ca3a3a3e8a373ffd495d18c8c"
    "45735c5c455c2e5c7369466fbdc8bc2e2e5c233e4a738ca3455c8c452e5c8c5c5ca37373e9e0d0ba735c5c5c5c6e817e"
    "d18c73455c5c5c737345738ca3baa3ffd18ca35c8cb4b49ea3baba4545738c5c73883f4773a3a3a8bcc1734545a8d6db"
    "719d8354667d748189555c5f696c6d5d7282cdc3a4375285b39c7678bebd8c8c877f82805d4a43b98a5ace7f58ecbb60"
    "c4956dbc787057616e738c73355f5dfaf5e8f7bc87c0bdb5debb862a4372725877dad6cd14181f5c5c5cf9d9a15b8a9a"
    "57616ec3a680adb2b3393b3ed7b4a8e6c19a737373a9a59cdccea8286562ae7452d1a373a37c5b28656283664f9c595f"
    "8d7b6a8d7b6a4578727f82809b9f90a25f70e09f44c78f845f778d393b3ed0b586c4956d29343ee9976c92728da3a3a3"
    "fdf2d6cc665e9b9f905c5c5c6b9aacd78f3d6d7481949a9bcdc3a46d6fa5adb2b34d4f50f7ca71725877a3a3a3764827"
    "3f4a52838c92233445a8d6dbc0bdb5d7e8ef435e69b4b49efaf5e87d88bc598d7ca18d70a34c41e3a4879b9f90a6662f"
    "bbcfb520272ee8794456659af9d9a11a315e83688a27485d405b43dad6cd90b69dbcdfde94b7b9845041949a9ba9a59c"
    "b4a288eb655e756e5e9b8198b37a832d4b36c0bdb5555c5f905e47ac5a49ffd18c00172e825e6b1c4f52e58a5e2a2c30"
    "354b65725064735847b39c768395a0357b71b28e89dad6cd6359517d88bcd8e8cfcb8239dad6cd3f4a52a3baa33d3334"
    "1b243c181845d6d0bb73584745455c6aa4965b725dd7b4a87eaab27eaab24d4f503f4a52cb9e5fe6ab55f6e5b2a6662f"
    "6c849645738c262e37812a48e6d8c5e3cfb69cc6bfb3605a90b69dadc2a429343e405b437ec9a7d0d4d3c0bdb5bbcdd2"
    "6f625a4f3e3a9f6a4d8f745bf6e5b2393b3e8e8b719b3630f1ba73438d7decc88d8ea6b58c8c87c09b9995485f879e88"
)))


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


def quantize(pixels, channels, palette=None):
    colors = list(zip(*(pixels[i::channels] for i in range(channels))))
    histogram = Counter(colors)
    if palette is not None:
        indices = nearest_colors(histogram, palette, range(channels))
    elif len(histogram) <= MAX_COLORS:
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


def compact_palette(width, palette, indices):
    """Coalesce close shades, giving preference to boundaries between them."""
    counts = Counter(indices)
    neighbors = Counter()
    flat = Counter()
    rows = [indices[offset:offset + width] for offset in range(0, len(indices), width)]
    for row in rows:
        neighbors.update(zip(row, row[1:]))
    for above, row in zip(rows, rows[1:]):
        neighbors.update(zip(above, row))
    for above, row, below in zip(rows, rows[1:], rows[2:]):
        flat.update(color for color, left, right, up, down in
                    zip(row[1:-1], row, row[2:], above[1:-1], below[1:-1])
                    if color == left == right == up == down)

    # Keep the established fills exact. Allow progressively more latitude for
    # small flat details and for edge shades, while bounding the change in tint.
    locked = {i for i in counts if flat[i] > 200}
    limits = {i: 8 if flat[i] > 4 else 14 for i in counts}
    groups = {i: ([i], palette[i], counts[i] + 3 * flat[i]) for i in sorted(counts)}
    pending = []

    def queue(first, second):
        if first in locked and second in locked:
            return
        left, a, left_weight = groups[first]
        right, b, right_weight = groups[second]
        weight = left_weight + right_weight
        if first in locked:
            color = a
        elif second in locked:
            color = b
        else:
            color = tuple((x * left_weight + y * right_weight + weight // 2) // weight for x, y in zip(a, b))
        members = left + right
        largest_delta = 0
        for i in members:
            deltas = [x - y for x, y in zip(palette[i], color)]
            delta = max(map(abs, deltas))
            if delta > limits[i] or max(deltas) - min(deltas) > 8:
                return
            largest_delta = max(largest_delta, delta)
        boundaries = sum(neighbors[x, y] + neighbors[y, x] for x in left for y in right)
        distance = sum((x - y) ** 2 for x, y in zip(a, b))
        heappush(pending, (distance / (1 + sqrt(boundaries)), largest_delta, first, second, members, color, weight))

    for first, second in combinations(groups, 2):
        queue(first, second)
    next_id = len(palette)
    while pending:
        _, _, first, second, members, color, weight = heappop(pending)
        if first not in groups or second not in groups:
            continue
        del groups[first], groups[second]
        if first in locked or second in locked:
            locked.add(next_id)
        groups[next_id] = members, color, weight
        for other in groups:
            if other != next_id:
                queue(other, next_id)
        next_id += 1

    # Assign compact indices in frequency order without changing any pixels further.
    order = sorted(groups.values(), key=lambda group: -sum(counts[i] for i in group[0]))
    remap = bytearray(256)
    compacted = []
    for members, color, _ in order:
        for i in members:
            remap[i] = len(compacted)
        compacted.append(color)
    return compacted, indices.translate(remap)


def chunk(name, payload):
    return pack(">I", len(payload)) + name + payload + pack(">I", zlib.crc32(name + payload))


def encode_indexed(width, height, palette, indices):
    header = pack(">IIBBBBB", width, height, 8, 3, 0, 0, 0)
    rgb = bytes(channel for color in palette for channel in color[:3])
    alpha = bytes(color[3] for color in palette if len(color) == 4).rstrip(b"\xff")
    scanlines = b"".join(b"\0" + indices[offset:offset + width] for offset in range(0, len(indices), width))
    # Filter 0 keeps repeated index runs intact. An 8 KiB window and memLevel 5
    # gave the smallest stream for the compacted palette.
    encoder = zlib.compressobj(level=9, wbits=13, memLevel=5)
    compressed = encoder.compress(scanlines) + encoder.flush()
    return (SIGNATURE + chunk(b"IHDR", header) + chunk(b"PLTE", rgb)
            + (chunk(b"tRNS", alpha) if alpha else b"")
            + chunk(b"IDAT", compressed) + chunk(b"IEND", b""))


def indexed_png(png, palette=None, *, compact=False, output_palette=None):
    width, height, channels, pixels = read_truecolor(png)
    palette, indices = quantize(pixels, channels, palette)
    if output_palette is not None:
        if len(output_palette) != len(palette):
            raise ValueError("Output palette must have one color for each quantized color")
        palette = list(dict.fromkeys(output_palette))
        positions = {color: i for i, color in enumerate(palette)}
        indices = indices.translate(bytes(positions[color] for color in output_palette).ljust(256, b"\0"))
    elif compact and channels == 3:
        palette, indices = compact_palette(width, palette, indices)
    return encode_indexed(width, height, palette, indices)
