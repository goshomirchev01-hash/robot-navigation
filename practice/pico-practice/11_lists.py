#scores = [10, 25, 7] # sqare brackets = list 
# we can start with an empty list and add as we go using .append()
#scores = [] # list is currenstly empty 
#scores.append(10) # adding to list scores using .append we can place anything iside it, int, str, even another list
#scores.append(25)
#print(scores) # it printed [10, 25]

#number = [] 
#for x in range(9):
 #   number.append(x + 1) 

#print(number) # it printed [1, 2, 3, 4, 5, 6, 7, 8, 9]

#TUPLES = SEVERAL VALUES GLUED TOGETHER IN () SEPARATED BY , 
#table = []
#table.append((0, 10, 67)) # it will be smt like this, eg 0=time 10=left 67=right
#table.append((10, 100, 125)) # also we need double brackets, a set for .append() and one for the tuples=> (10, 100, 125)
#print(table) # => [(0, 10, 67), (10, 100, 125)]

#for time_ms, left, right in table:
 #   print(time_ms, left, right) # using a for loop like this neans we now get them in a row 0 10 67
#                                                                                           10 100 125 

#log = []
#for x in range(5):
 #   log.append((x+1, x*10))
#for x in log:
 #   print(x)
# we can do better, as for the robot we will have to unpack each value into boxes  so we do this instead
#for number, value in log:
 #   print(number, value)

#WRITING A FILE:
#with open("test.csv", "w") as file:
#    file.write("number, value \n") # unlike print it doesnt add a new line each time so we need "\n"
#open opens a file called test.scv
# w means write and it creates a file if it isnt there. CAREFUL "W" ALSO MEANS WIPE EXISTING FILE HENCE WHY WE CREATE A NEW ONE EACH TIME
# with ... as file names the open file file and eveyrhing indented can write on it, when the inded ends the files is closed and saved automatically

number = 3
value = 30 
file.write(f"{number}, {value}\n")




