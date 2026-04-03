from BinTree import Tree
from Polygon import Polygon


def get_polygon_string(data):
    if data is None:
        return 'None'

    res = 'Polygon|'
    res += f'{len(data.points)}|'
    for point in data.points:
        res += f'{point.x} {point.y} {point.z}|'
    res += f'{data.n.x} {data.n.y} {data.n.z}|{data.color}|{data.outline}|True'
    return res


def export_bin_tree(bin_tree: Tree = None, filename=None):
    if bin_tree is None or filename is None:
        return False
    try:
        if bin_tree.root is None:
            return
        stack = [(bin_tree.root, 0)]
        with open(filename, 'w') as f:
            res = get_polygon_string(bin_tree.root.data)
            if res:
                f.write(res + '\n')
            while len(stack) > 0:
                vert = stack.pop()
                if vert[1] == 0:
                    if vert[0].left is None:
                        f.write(get_polygon_string(None) + '\n')
                        stack.append((vert[0], 1))
                    else:
                        res = get_polygon_string(vert[0].left.data)
                        if res:
                            f.write(res + '\n')
                        stack.append((vert[0], 1))
                        stack.append((vert[0].left, 0))
                elif vert[1] == 1:
                    if vert[0].right is None:
                        f.write(get_polygon_string(None) + '\n')
                    else:
                        res = get_polygon_string(vert[0].right.data)
                        if res:
                            f.write(res + '\n')
                        stack.append((vert[0].right, 0))
    except Exception as ex:
        print(f'export error: {ex}')
