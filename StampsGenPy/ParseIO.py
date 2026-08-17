
def numberToString(num):
    num=int(num)
    retStr=""
    if num<10:
        retStr="0000" + str(num)
    elif num<100:
        retStr="000"+str(num)
    elif num<1000:
        retStr="00"+str(num)
    elif num<10000:
        retStr="0"+str(num)
    else:
        retStr=str(num)
    return retStr

def lineToStr(line_ar):
    outStr=""
    for i in range(len(line_ar)):
        outStr+=str(line_ar[i])
        outStr+=","
    outStr+="\n"
    return outStr

def writeLine(ffileOut,line):
    ofile=open(ffileOut,"w")
    outStr=lineToStr(line)
    ofile.write(outStr)
    ofile.close()

def writeLineS(ffileOut, lineArr):
    ofile=open(ffileOut,"w")
    len_multi_line_array=len(lineArr)
    for i in range(len_multi_line_array):
        line_ar=lineArr[i]
        outStr=lineToStr(line_ar)
        ofile.write(outStr)
    ofile.close()