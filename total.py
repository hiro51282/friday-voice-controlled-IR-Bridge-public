binary_numbers = [
    "00010001",
    "11011010",
    "00100111",
    "00000000",
    "00000000",
    "01001001",
    "00101110",
    "00000000",
    "01010000",
    "00000000",
    "00000000",
    "00000110",
    "01100000",
    "00000000",
    "00000000",
    "11000011",
    "00000000",
    "00000000"
]

# Convert binary numbers to decimal, sum them, and convert the result back to binary
total_sum = sum(int(b, 2) for b in binary_numbers)
total_sum_binary = bin(total_sum)[2:]

print(total_sum_binary)

sumdata=0
for b in binary_numbers:
    bdata = int(b,2)
    sumdata +=bdata 
print(sumdata)