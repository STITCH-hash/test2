from collections import deque

win = deque(maxlen=3)

win.append(1)
win.append(2)
win.append(3)
win.append(4)

print(len(win))