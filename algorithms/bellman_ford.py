# Алгоритм Беллмана–Форда — Андрій, Issue #6
def ford(graf,start):
  ''' власне сам алгоритм що повертає словник відсатні від вершини старт до всіх інших'''
    dist={}
    for i in graf:
        dist[i]=float('inf')
    dist[start]=0

    for _ in range(len(graf)-1):
        change=False
        for u in graf:
            for v,w in graf[u]:
                if dist[v]>dist[u]+w:
                    dist[v]=dist[u]+w
                    change=True
        if not change:
            break
    return dist
