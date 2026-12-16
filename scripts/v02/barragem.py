def barragem(x=54,y=5):
    c=grupo('09 Barragem')
    parte(c,'Dique',(x,y,0),(12,24,2),terra)
    parte(c,'Bacia',(x,y,2),(10,22,.03),agua)
    for i in [-1,1]:
        parte(c,'Crista',(x+5.5*i,y,2),(1,24,.55),piso)
        parte(c,'Crista',(x,y+11.5*i,2),(10,1,.55),piso)
barragem()
