from delta_config import split_delta, clip_dist_delta


def get_point_intersect(normal, p1, p2, plane_point):
    edge_vec = p2 - p1
    if edge_vec.length > 1e-10:
        denominator = normal.scal(edge_vec)
        if abs(denominator) > 1e-10:
            t = max(0, min(1, (normal.scal(plane_point - p1)) / denominator))
            return p1 + edge_vec * t
    return None


def clip_polygon_two_lists(plane, pol):
    if len(pol.points) < 3:
        return [], []

    plane_point = plane.points[0]
    normal = plane.n.normalize()

    # значения скалярных произведений векторов от плоскости к точке и нормали плоскости
    distances = [normal.scal((point - plane_point).normalize()) for point in pol.points]
    epsilon = split_delta

    # если все точки перед плоскостью (со стороны направления нормали)
    if all(d >= -epsilon for d in distances):
        return pol.points[:], []

    # если все точки за плоскостью (со стороны против направления нормали)
    if all(d <= epsilon for d in distances):
        return [], pol.points[:]

    input_list = pol.points[:]
    output_list = [[], []]

    # добавляем первую точку в конец для замыкания
    input_list.append(input_list[0])
    distances.append(distances[0])

    # последний тип: 1 - по нормали, -1 - против
    last_type = ((distances[0] < epsilon) * 1) - ((distances[0] > -epsilon) * 1)
    if last_type == 0:
        # он не может быть 0 так как дял пограничных точек используется тип последней не пограничной точки
        last_type = (1 - 2 * distances[0] < 0)
    is_last_eps = last_type == 0

    for i in range(len(input_list) - 1):
        current_point = input_list[i]
        next_point = input_list[i + 1]
        next_dist = distances[i + 1]

        next_type = ((next_dist < epsilon) * 1) - ((next_dist > -epsilon) * 1)

        # если следующая пограничная
        if next_type == 0:
            # в зависимости от прошлой добавляем в один из двух списков
            is_first = bool(last_type == 1)
            if len(output_list[is_first]) == 0 or (output_list[is_first][-1] - next_point).length > clip_dist_delta:
                output_list[is_first].append(next_point)
            is_last_eps = True
        else:
            # если следующая - не пограничная точка
            is_first = bool(next_type == 1)
            # если предыдущая - пограничная
            if is_last_eps:
                if last_type != next_type:
                    if len(output_list[is_first]) == 0 or (
                            output_list[is_first][-1] - current_point).length > clip_dist_delta:
                        output_list[is_first].append(current_point)

                    if len(output_list[is_first]) == 0 or (
                            output_list[is_first][-1] - next_point).length > clip_dist_delta:
                        output_list[is_first].append(next_point)
                else:
                    if len(output_list[is_first]) == 0 or (
                            output_list[is_first][-1] - next_point).length > clip_dist_delta:
                        output_list[is_first].append(next_point)
            else:
                if last_type == next_type:
                    if len(output_list[is_first]) == 0 or (
                            output_list[is_first][-1] - next_point).length > clip_dist_delta:
                        output_list[is_first].append(next_point)
                else:
                    intersect_point = get_point_intersect(normal, p1=current_point, p2=next_point,
                                                          plane_point=plane_point)
                    if intersect_point is not None:
                        if len(output_list[is_first]) == 0 or (
                                output_list[is_first][-1] - intersect_point).length > clip_dist_delta:
                            output_list[is_first].append(intersect_point)

                        if len(output_list[is_first]) == 0 or (
                                output_list[is_first][-1] - next_point).length > clip_dist_delta:
                            output_list[is_first].append(next_point)

                        if len(output_list[not is_first]) == 0 or (
                                output_list[not is_first][-1] - intersect_point).length > clip_dist_delta:
                            output_list[not is_first].append(intersect_point)
            last_type = next_type

    # удаляем дублирующуюся первую точку, если она есть
    if len(output_list[0]) > 1 and output_list[0][0] == output_list[0][-1]:
        output_list[0].pop()

    if len(output_list[1]) > 1 and output_list[1][0] == output_list[1][-1]:
        output_list[1].pop()

    return (output_list[0] if len(output_list[0]) > 2 else []), (output_list[1] if len(output_list[1]) > 2 else [])


def clip_polygon(normal, plane_point, pol):
    if len(pol.points) < 3:
        return []

    normal = normal.normalize()

    # список скалярных произведений векторов от точки плоскости к точкам полигона на нормаль плоскости отсечения
    distances = [normal.scal((point - plane_point).normalize()) for point in pol.points]
    epsilon = split_delta

    # если все точки против стороны направления нормали, то пустой список
    if all(d <= epsilon for d in distances):
        return []
    # если все точки со стороны направления нормали от плоскости, то возвращаются все точки
    if all(d >= -epsilon for d in distances):
        return pol.points[:]

    # алгоритм отсечения Сазерленда-Ходгмана

    input_list = pol.points[:]
    output_list = []

    # добавляем первую точку в конец для замыкания
    input_list.append(input_list[0])
    distances.append(distances[0])

    for i in range(len(input_list) - 1):
        current_point = input_list[i]
        next_point = input_list[i + 1]
        current_dist = distances[i]
        next_dist = distances[i + 1]

        # если обе точки видимы (со стороны направления нормали)
        if current_dist >= 0 and next_dist >= 0:
            output_list.append(next_point)

        # если текущая точка видима, следующая невидима
        elif current_dist >= 0 > next_dist:
            output_list.append(get_point_intersect(normal, p1=current_point, p2=next_point,
                                                   plane_point=plane_point))

        # если текущая точка невидима, следующая видима
        elif current_dist < 0 <= next_dist:
            output_list.append(get_point_intersect(normal, p1=current_point, p2=next_point,
                                                   plane_point=plane_point))
            output_list.append(next_point)

    # удаляем дублирующуюся первую точку, если она есть
    if len(output_list) > 1 and output_list[0] == output_list[-1]:
        output_list.pop()

    return output_list if len(output_list) > 2 else []
