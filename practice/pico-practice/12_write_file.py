log = []
for x in range(5):
    log.append((x+1, x*10)) # REMEBER 2 SETS OF BRACKETS, ONE FOR THE TUPLE AND ONE FOR APPEND

with open ("test.csv", "w") as file: #file is just a temp name whilt its open, once closed and saved it is test.csv
    file.write("number,value\n")
    for number,value in log:
        file.write(f"{number},{value}\n")

with open ("test.csv") as file: # opening the same file again, no "w" so we are in read mode
    print(file.read())