line = "D 45 -30" # thats the line coming from the Pi to the Pico

parts = line.split()
print(parts)
print(parts[1], parts[2])
left = int(parts[1])
right = int(parts[2])
print(left + right)
print(len(parts))