import cv2
c = cv2.imread('clean.png'); hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
pts = dict(stripL=(150, 390), stripL2=(90, 560), stripR=(800, 560), stripR2=(780, 680), head=(500, 400),
           headshadow=(420, 600), bg=(60, 100), bgR=(880, 250), bgdiag=(860, 150), tape=(440, 320))
for name, (x, y) in pts.items():
    print(name, c[y, x][::-1], hsv[y, x])
