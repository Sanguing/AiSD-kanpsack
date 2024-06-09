import numpy as np
import random
from time import perf_counter

def file_extraction(f):
    items = []
    with open(f, 'r') as file:
        items_amount, knapsack_capacity = map(int, list(file.readline().strip().split(' ')))
        i = 1
        for line in file:
            items.append([i, list(map(int, line.strip().split(' ')))])
            i += 1
            
    # print(f"{items_amount = }\n{knapsack_capacity = }")
    # print(items, '\n')
    # for i in range(len(items)):
        # print(f"item: {items[i][0]}: \t weight: {items[i][1][0]}\t value: {items[i][1][1]}")
    return items_amount, knapsack_capacity, items


def generate_instance(how_many_items, max_item_size, max_item_value, max_capacity):
    items = []
    for i in range(how_many_items):
        item_size = random.randint(1, max_item_size)
        item_value = random.randint(1, max_item_value)
        items.append([i + 1, [item_size, item_value]])
    
    capacity = random.randint(1, max_capacity)
    # print(f"items_amount = {how_many_items}\nknapsack_capacity = {capacity}\n")
    return items, capacity


def generate_instance_two(how_many_items, max_item_size, max_item_value, capacity):
    items = []
    for i in range(how_many_items):
        item_size = random.randint(1, max_item_size)
        item_value = random.randint(1, max_item_value)
        items.append([i + 1, [item_size, item_value]])
    
    # print(f"items_amount = {how_many_items}\nknapsack_capacity = {capacity}\n")
    return items


def greedy(c, it):
    
    items = it.copy()
    total_weight = 0
    items_inside = []
    value = 0
    
    t1 = perf_counter()
    for i in range(len(items)):
        items[i][1].extend([items[i][1][1]/items[i][1][0]])
    items.sort(key = lambda x: x[1][2], reverse = True)

    while total_weight < c and len(items) > 0:
        if total_weight + items[0][1][0] <= c:
            items_inside.append(items[0][0])
            total_weight += items[0][1][0]
            value += items[0][1][1]
        # wymaganie dla wersji binarnej
        items.pop(0)
    
    t2 = perf_counter()
    t_greedy = round(t2 - t1, 5)
    # print(f"ii_greedy = {items_inside}\n{value = }\n{total_weight = }")
    return total_weight, items_inside, value, t_greedy
    

def dynamic(c, items):
    
    total_weight = 0
    cost_matrix = np.zeros((1 + len(items), c + 1))
    items_inside = []
    
    t1 = perf_counter()
    # zapis macierzy
    for i in range(1, len(items) + 1):
        for j in range(1, c + 1):
            if items[i - 1][1][0] > j:
                cost_matrix[i, j] = cost_matrix[i - 1, j]
            else:
                cost_matrix[i, j] = max(cost_matrix[i - 1, j], cost_matrix[i - 1, j - items[i - 1][1][0]] + items[i - 1][1][1])

    # odczyt macierzy
    value = cost_matrix[i, j]
    i = len(items)
    j = c
    while i > 0 and j > 0:
        if cost_matrix[i, j] != cost_matrix[i - 1, j]:
            items_inside.append(i)
            j -= items[i - 1][1][0]
            total_weight += items[i - 1][1][0]
        i -= 1

    t2 = perf_counter()
    t_dynamic = round(t2 - t1, 5)
    return cost_matrix, items_inside, value, total_weight, t_dynamic
    

def brute(c, items):
    
    t1 = perf_counter()
    brute_matrix = np.zeros((2 ** len(items), len(items) + 4), dtype = object)
    
    for i in range(2 ** len(items)):
        s = bin(i)[2:]
        k = 0
        while k < len(s):
            brute_matrix[i][len(items) - 1 - k] = s[-1-k]
            k += 1

        pom = []
        weight = 0
        value = 0
        
        for j in range(len(items) - 1, -1, -1):
            # display items in knapsack, weight, value
            if brute_matrix[i][j] == '1':
                pom.append(j + 1)
                weight += items[j][1][0]
                value += items[j][1][1]

        brute_matrix[i][len(items)] = pom
        brute_matrix[i][len(items) + 1] = weight
        brute_matrix[i][len(items) + 3] = value
        
        # check if setup possible
        if weight <= c:
            brute_matrix[i][len(items) + 2] = True
        else:
            brute_matrix[i][len(items) + 2] = False
    
    t2 = perf_counter()
    t_brute = round(t2 -t1, 5)
    return brute_matrix, t_brute
    
    
if __name__ == "__main__":
    
    print('\nTXT FILE DATA EXTRACTION:\n')
    items_amount, knapsack_capacity, items = file_extraction('input.txt')
    print('\n--------------------------------\n')
    # items, knapsack_capacity = generate_instance(10, 10, 12, 50)
    
    print('\nGREEDY ALGORITHM:\n') 
    w, ii_greedy, v, t_g = greedy(knapsack_capacity, items)
    print('\n--------------------------------\n')
    
    
    print('DYNAMIC ALGORITHM:\n')
    print(items, '\n')
    dp, ii_dyn, value, total_weight, t_d = dynamic(knapsack_capacity, items)
    for a in dp:
        for b in a:
            print(b, end = '\t')
        print()
    print(f"\nii_dynamic = {ii_dyn}\n{value = }\n{total_weight = }")
    print('\n--------------------------------\n')
    
    
    print('BRUTE_FORCE ALGORITHM:\n')
    bf, t_b = brute(knapsack_capacity, items)
    # display brute force matrix
    for a in bf:
        for b in a:
            if type(b) == list:
                for c in b:
                    print(c, end= ' ')
                if len(b) > 3:
                    print('', end = '\t')
                else: 
                    print('', end = '\t\t')
            else:
                print(b, end = '\t')
        print()
        
    # find best solution in a matrix
    is_available = bf[:, len(items) + 2]
    values = bf[:, len(items) + 3]
    res = 0
    index = 0
    for i in range(len(values)):
        if values[i] > res and is_available[i] == True:
            res = values[i]
            index = i
            
    print(f"\nii_bruteforce = {bf[index][len(items)]}\nValue= {bf[index][-1]}\nTotal weight= {bf[index][len(items) + 1]}")