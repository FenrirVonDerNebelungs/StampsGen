import WriteStamps

if __name__=="__main__":
    scale_r = 7.0
    imgFullDim = 562*2+1
    imgHalfDim = int(round((imgFullDim-1)/2.0))
    stampsGenerator = WriteStamps.WriteStamps(scale_r, imgHalfDim)
    stampsGenerator.run()
print("hello world")
