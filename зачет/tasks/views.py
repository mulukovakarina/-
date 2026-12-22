import json
import math

from django.shortcuts import render, redirect, get_object_or_404
from .models import Calculation


def home(request):
    result = None
    error = None
    graph = None
    form_data = {}

    if request.method == 'POST':
        task_type = request.POST.get('task_type', 'quadratic')
        form_data = request.POST.dict()

        try:
            if task_type == 'quadratic':
                a = float(request.POST.get('a', '').replace(',', '.'))
                b = float(request.POST.get('b', '').replace(',', '.'))
                c = float(request.POST.get('c', '').replace(',', '.'))

                if a == 0:
                    raise ValueError('Коэффициент a не должен быть равен нулю.')

                d = b * b - 4 * a * c
                vertex_x = -b / (2 * a)
                vertex_y = a * vertex_x ** 2 + b * vertex_x + c

                if d > 0:
                    x1 = (-b + math.sqrt(d)) / (2 * a)
                    x2 = (-b - math.sqrt(d)) / (2 * a)
                    roots = f'x1 = {x1:.2f}, x2 = {x2:.2f}'
                elif d == 0:
                    x1 = -b / (2 * a)
                    roots = f'x = {x1:.2f}'
                else:
                    roots = 'Действительных корней нет.'

                result = f'Дискриминант: D = {d:.2f}\n{roots}\nВершина параболы: ({vertex_x:.2f}; {vertex_y:.2f})'
                xs = [vertex_x + i / 2 for i in range(-20, 21)]
                ys = [a * x * x + b * x + c for x in xs]
                graph = {'labels': xs, 'values': ys, 'roots': [], 'vertex': vertex_y}
                if d >= 0:
                    graph['roots'] = [(-b + math.sqrt(d)) / (2 * a), (-b - math.sqrt(d)) / (2 * a)]
                root_values = [None for x in xs]
                for root in graph['roots']:
                    root_index = min(range(len(xs)), key=lambda i: abs(xs[i] - root))
                    root_values[root_index] = 0
                vertex_values = [None for x in xs]
                vertex_index = min(range(len(xs)), key=lambda i: abs(xs[i] - vertex_x))
                vertex_values[vertex_index] = vertex_y
                graph['root_values'] = json.dumps(root_values)
                graph['vertex_values'] = json.dumps(vertex_values)
                graph['labels'] = json.dumps(graph['labels'])
                graph['values'] = json.dumps(graph['values'])
                title = 'Квадратное уравнение'
                summary = f'a={a}, b={b}, c={c}'

            else:
                figure = request.POST.get('figure', 'circle')
                if figure == 'circle':
                    r = float(request.POST.get('radius', '').replace(',', '.'))
                    if r <= 0:
                        raise ValueError('Радиус должен быть больше нуля.')
                    area = math.pi * r * r
                    perimeter = 2 * math.pi * r
                    result = f'Площадь круга: S = π × {r}² = {area:.2f}\nДлина окружности: P = 2 × π × {r} = {perimeter:.2f}'
                    graph = {'figure': 'circle', 'radius': r}
                    summary = f'Круг, радиус={r}'
                    title = 'Геометрия: круг'
                elif figure == 'rectangle':
                    width = float(request.POST.get('width', '').replace(',', '.'))
                    height = float(request.POST.get('height', '').replace(',', '.'))
                    if width <= 0 or height <= 0:
                        raise ValueError('Стороны должны быть больше нуля.')
                    area = width * height
                    perimeter = 2 * (width + height)
                    result = f'Площадь прямоугольника: S = {width} × {height} = {area:.2f}\nПериметр: P = 2 × ({width} + {height}) = {perimeter:.2f}'
                    graph = {'figure': 'rectangle', 'width': width, 'height': height}
                    summary = f'Прямоугольник, стороны={width} и {height}'
                    title = 'Геометрия: прямоугольник'
                else:
                    side_a = float(request.POST.get('side_a', '').replace(',', '.'))
                    side_b = float(request.POST.get('side_b', '').replace(',', '.'))
                    side_c = float(request.POST.get('side_c', '').replace(',', '.'))
                    if min(side_a, side_b, side_c) <= 0 or side_a + side_b <= side_c or side_a + side_c <= side_b or side_b + side_c <= side_a:
                        raise ValueError('Такие стороны не образуют треугольник.')
                    p = (side_a + side_b + side_c) / 2
                    area = math.sqrt(p * (p-side_a) * (p-side_b) * (p-side_c))
                    perimeter = side_a + side_b + side_c
                    result = f'Полупериметр: p = {p:.2f}\nПлощадь по формуле Герона: S = {area:.2f}\nПериметр: P = {perimeter:.2f}'
                    graph = {'figure': 'triangle', 'a': side_a, 'b': side_b, 'c': side_c}
                    summary = f'Треугольник, стороны={side_a}, {side_b}, {side_c}'
                    title = 'Геометрия: треугольник'

            Calculation.objects.create(
                task_type=task_type,
                title=title,
                input_data=json.dumps(form_data, ensure_ascii=False),
                result=result
            )

        except (ValueError, TypeError, ZeroDivisionError) as e:
            error = str(e) or 'Проверьте введённые данные.'

    history = Calculation.objects.all()[:5]
    return render(request, 'tasks/list.html', {
        'result': result, 'error': error, 'graph': graph,
        'form_data': form_data, 'history': history
    })


def history(request):
    calculations = Calculation.objects.all()
    return render(request, 'tasks/history.html', {'calculations': calculations})


def open_calculation(request, calculation_id):
    calculation = get_object_or_404(Calculation, id=calculation_id)
    data = json.loads(calculation.input_data)
    data['task_type'] = calculation.task_type
    graph = None

    if calculation.task_type == 'quadratic':
        a = float(data['a'])
        b = float(data['b'])
        c = float(data['c'])
        vertex_x = -b / (2 * a)
        xs = [vertex_x + i / 2 for i in range(-20, 21)]
        ys = [a * x * x + b * x + c for x in xs]
        graph = {'labels': xs, 'values': ys}
        d = b * b - 4 * a * c
        roots = []
        if d >= 0:
            roots = [(-b + math.sqrt(d)) / (2 * a), (-b - math.sqrt(d)) / (2 * a)]
        root_values = [None for x in xs]
        for root in roots:
            root_index = min(range(len(xs)), key=lambda i: abs(xs[i] - root))
            root_values[root_index] = 0
        vertex_y = a * vertex_x ** 2 + b * vertex_x + c
        vertex_values = [None for x in xs]
        vertex_index = min(range(len(xs)), key=lambda i: abs(xs[i] - vertex_x))
        vertex_values[vertex_index] = vertex_y
        graph['root_values'] = json.dumps(root_values)
        graph['vertex_values'] = json.dumps(vertex_values)
        graph['labels'] = json.dumps(graph['labels'])
        graph['values'] = json.dumps(graph['values'])
    elif data.get('figure') == 'circle':
        graph = {'figure': 'circle', 'radius': float(data['radius'])}
    elif data.get('figure') == 'rectangle':
        graph = {'figure': 'rectangle', 'width': float(data['width']), 'height': float(data['height'])}
    elif data.get('figure') == 'triangle':
        graph = {'figure': 'triangle', 'a': float(data['side_a']), 'b': float(data['side_b']), 'c': float(data['side_c'])}

    return render(request, 'tasks/list.html', {
        'result': calculation.result,
        'graph': graph,
        'form_data': data,
        'history': Calculation.objects.all()[:5],
        'opened': True
    })


def delete_calculation(request, calculation_id):
    calculation = get_object_or_404(Calculation, id=calculation_id)
    calculation.delete()
    return redirect('history')
