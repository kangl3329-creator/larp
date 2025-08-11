def test1():
    import importlib
    func = getattr(importlib.import_module('app.widget.lixinsha'), 'chapter_transfer')
    func(scene_name='test')
    
def test2():
    yield 1
    yield 2
    
def double_yield():
    x = yield
    while True:
        x = yield x * 2

    
    



if __name__ == '__main__':
    # g = test2()
    # print(next(g))
    # print(next(g))
    # print(next(g))
    
    g = double_yield()
    next(g)
    print(g.send(10))
    # print(g.send(5))