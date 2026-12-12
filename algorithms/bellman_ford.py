# Алгоритм Беллмана–Форда — Андрій, Issue #6
def ford(graf,start):
    ''' власне сам алгоритм що повертає словник відсатні від вершини старт до всіх інших
    2.0 тепер алгоритм ще повертає шлях як дойти до вершини словником парент
    '''
    dist={}
    parent={}

    for i in graf:
        dist[i]=float('inf')
        parent[i]=None
    dist[start]=0
    parent[start]=None

    for _ in range(len(graf)-1):
        change=False
        for u in graf:
            for v,w in graf[u]:
                if dist[v]>dist[u]+w:
                    dist[v]=dist[u]+w
                    parent[v]=u
                    change=True
        if not change:
            break
    return dist,parent
