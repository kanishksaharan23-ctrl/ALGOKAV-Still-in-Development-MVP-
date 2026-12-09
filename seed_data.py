import json
from datetime import datetime
from .database import engine, Base, SessionLocal
from .models import User, Problem, RoadmapStage, StudyGroup, UserProgress, UserSubmission

def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Check if already seeded
    if db.query(Problem).count() >= 100:
        print("Database already seeded with 100 problems.")
        db.close()
        return

    print("Clearing and seeding fresh ALGOKAV database...")
    db.query(UserSubmission).delete()
    db.query(UserProgress).delete()
    db.query(StudyGroup).delete()
    db.query(RoadmapStage).delete()
    db.query(Problem).delete()
    db.query(User).delete()
    db.commit()

    # 1. Create Default User
    demo_user = User(
        username="iiitt_coder",
        name="Arjun Sharma",
        email="arjun.iiitt@algokav.edu",
        college="IIIT Trichy",
        experience_level="Intermediate",
        rating=1420,
        current_stage="Strings, Recursion and Sorting",
        streak_days=5,
        last_active_date=datetime.utcnow().strftime("%Y-%m-%d"),
        avatar_url="https://api.dicebear.com/7.x/bottts/svg?seed=ArjunIIITT"
    )
    db.add(demo_user)
    db.commit()
    db.refresh(demo_user)

    # 2. Roadmap Stages (8 Stages as specified)
    stages_data = [
        {
            "stage_order": 1,
            "title": "Programming Fundamentals",
            "slug": "programming-fundamentals",
            "description": "Master syntax, variables, data types, standard I/O in C++/Python/Java, arithmetic operators and bitwise logic.",
            "prerequisites": "None (Absolute Beginner)",
            "target_count": 15,
            "estimated_hours": 10,
            "icon_name": "Terminal"
        },
        {
            "stage_order": 2,
            "title": "Conditions, Loops, Functions & Arrays",
            "slug": "conditions-loops-arrays",
            "description": "Control flow, nested iterations, function scope, memory layout of 1D and 2D arrays, frequency arrays and prefix sums.",
            "prerequisites": "Programming Fundamentals",
            "target_count": 20,
            "estimated_hours": 18,
            "icon_name": "Cpu"
        },
        {
            "stage_order": 3,
            "title": "Strings, Recursion & Sorting",
            "slug": "strings-recursion-sorting",
            "description": "String manipulations, palindrome checks, recursive leap of faith, call stack memory, merge sort, quick sort and counting sort.",
            "prerequisites": "Conditions, Loops & Arrays",
            "target_count": 15,
            "estimated_hours": 20,
            "icon_name": "Repeat"
        },
        {
            "stage_order": 4,
            "title": "Searching & Binary Search",
            "slug": "searching-binary-search",
            "description": "Linear scan vs logarithmic search, monotonic predicates, lower_bound, upper_bound, and binary search on answer space.",
            "prerequisites": "Sorting & Arrays",
            "target_count": 10,
            "estimated_hours": 15,
            "icon_name": "Search"
        },
        {
            "stage_order": 5,
            "title": "Linked Lists, Stacks & Queues",
            "slug": "linked-lists-stacks-queues",
            "description": "Singly/doubly linked lists, two-pointers cycle detection, LIFO stacks, monotonic stack patterns, queues, deques and sliding windows.",
            "prerequisites": "Recursion & Pointers",
            "target_count": 15,
            "estimated_hours": 22,
            "icon_name": "Layers"
        },
        {
            "stage_order": 6,
            "title": "Trees, Graphs & Hashing",
            "slug": "trees-graphs-hashing",
            "description": "Hash maps and hash sets, binary trees, BST properties, tree traversals (BFS/DFS), adjacency lists, cycle detection and shortest path basics.",
            "prerequisites": "Recursion & Queues",
            "target_count": 10,
            "estimated_hours": 25,
            "icon_name": "GitFork"
        },
        {
            "stage_order": 7,
            "title": "Greedy Algorithms & Dynamic Programming",
            "slug": "greedy-dynamic-programming",
            "description": "Greedy choice property, interval scheduling, memoization vs tabulation, knapsack patterns, longest common subsequence, and matrix DP.",
            "prerequisites": "Recursion & Graphs",
            "target_count": 10,
            "estimated_hours": 28,
            "icon_name": "Zap"
        },
        {
            "stage_order": 8,
            "title": "Advanced Competitive Programming (AlgoZenith Track)",
            "slug": "advanced-competitive-programming",
            "description": "Segment trees, Fenwick trees, Disjoint Set Union (DSU), Trie, Dijkstra/Bellman-Ford, modular arithmetic, number theory and bitmask DP.",
            "prerequisites": "Trees, Graphs & Dynamic Programming",
            "target_count": 15,
            "estimated_hours": 35,
            "icon_name": "Trophy"
        }
    ]

    for s in stages_data:
        stage_obj = RoadmapStage(**s)
        db.add(stage_obj)
    db.commit()

    # 3. College Study Groups (IIIT Trichy Circles)
    groups = [
        {
            "name": "IIIT Trichy — Alpha Coders",
            "college": "IIIT Trichy",
            "description": "Dedicated competitive programmers preparing for Codeforces Div 2/3 rounds and ICPC Regionals.",
            "members_count": 34,
            "weekly_target": "Complete 8 Binary Search & Monotonic Stack problems",
            "top_coder": "Kavya S. (1684)",
            "is_joined": True
        },
        {
            "name": "IIIT Trichy — DSA First-Years",
            "college": "IIIT Trichy",
            "description": "Friendly circle for 1st & 2nd year students tackling fundamentals, arrays, and recursion together.",
            "members_count": 58,
            "weekly_target": "Solve 12 Arrays & Two-Pointer problems",
            "top_coder": "Rohan M. (1390)",
            "is_joined": False
        },
        {
            "name": "IIIT Trichy — CP Division 1",
            "college": "IIIT Trichy",
            "description": "Advanced problem-solving circle focusing on Dynamic Programming on Trees, Segment Trees, and Graph flows.",
            "members_count": 19,
            "weekly_target": "Solve 5 Hard DP and Range Query problems",
            "top_coder": "Pranav T. (1810)",
            "is_joined": False
        },
        {
            "name": "National CP League: Inter-IIIT Circle",
            "college": "Inter-IIIT Hub",
            "description": "Collaborative study circle connecting coders from IIIT Trichy, IIIT Hyderabad, and IIIT Allahabad.",
            "members_count": 142,
            "weekly_target": "Weekend Speed Mock Contest & Editorial Review",
            "top_coder": "Dev V. (1940)",
            "is_joined": False
        }
    ]
    for g in groups:
        db.add(StudyGroup(**g))
    db.commit()

    # 4. Generate Exactly 100 Curated Problems (as specified in Section 8 of PRD)
    # Allocation:
    # 1. Programming fundamentals: 15
    # 2. Arrays and strings: 20
    # 3. Searching and sorting: 15
    # 4. Recursion and backtracking: 10
    # 5. Basic data structures: 15
    # 6. Trees, graphs and hashing: 10
    # 7. Advanced algorithms: 15
    # Total = 100!

    problems_catalog = []

    # Category 1: Programming Fundamentals (15 problems)
    cat1 = [
        ("Say Hello to ALGOKAV", "Write a program that takes a name and prints 'Welcome to ALGOKAV, {name}!'", "Easy", "name string", "Welcome string", "1 <= |name| <= 50", "Alice", "Welcome to ALGOKAV, Alice!", "Direct string output formatting"),
        ("Sum of Two Integers", "Calculate and print the sum of two integers A and B.", "Easy", "Two space-separated integers A and B", "Single integer A + B", "-10^9 <= A, B <= 10^9", "5 7", "12", "Simple arithmetic addition"),
        ("Even or Odd Checker", "Determine if a given positive integer N is Even or Odd.", "Easy", "Single integer N", "'Even' or 'Odd'", "1 <= N <= 10^9", "42", "Even", "Use modulo operator % 2"),
        ("Max of Three Numbers", "Given three distinct integers, output the maximum value.", "Easy", "Three space-separated integers", "Maximum integer", "-10^6 <= numbers <= 10^6", "10 45 23", "45", "Use nested conditions or std::max"),
        ("Multiplication Table", "Print first 5 multiples of N separated by spaces.", "Easy", "Integer N", "Five space-separated multiples", "1 <= N <= 1000", "3", "3 6 9 12 15", "Loop from i=1 to 5"),
        ("Factorial of a Small Number", "Compute N! for a non-negative integer N <= 12.", "Easy", "Integer N", "N factorial", "0 <= N <= 12", "5", "120", "Iterative multiplication or recursion"),
        ("Leap Year Identifier", "Determine if a given year Y is a leap year (divisible by 4 and not 100 unless divisible by 400).", "Easy", "Integer Y", "'YES' or 'NO'", "1 <= Y <= 3000", "2024", "YES", "Check conditions: (Y%400==0) || (Y%4==0 && Y%100!=0)"),
        ("Count Digits in Integer", "Count the number of decimal digits in a given positive integer.", "Easy", "Integer N", "Count of digits", "1 <= N <= 10^18", "12345", "5", "Repeated division by 10 or string length"),
        ("Reverse a Number", "Given an integer N, print its digits reversed without leading zeroes.", "Easy", "Integer N", "Reversed integer", "1 <= N <= 10^9", "12300", "321", "Extract digits modulo 10 and construct reversed integer"),
        ("Simple Calculator Operations", "Perform operation given operands A, B and operator character (+, -, *, /).", "Easy", "A op B", "Result of operation", "B != 0 for division", "10 + 20", "30", "Switch-case or if-else statements"),
        ("Check Prime Number", "Determine whether an integer N > 1 is a prime number.", "Medium", "Integer N", "'PRIME' or 'NOT PRIME'", "2 <= N <= 10^9", "17", "PRIME", "Check divisibility up to sqrt(N)"),
        ("Fibonacci Number Generator", "Find the N-th Fibonacci number where F(0)=0, F(1)=1.", "Easy", "Integer N", "F(N)", "0 <= N <= 30", "7", "13", "Iterative DP with two variables"),
        ("Sum of First N Natural Numbers", "Compute the sum 1 + 2 + ... + N.", "Easy", "Integer N", "Sum as integer", "1 <= N <= 10^6", "10", "55", "Use formula N*(N+1)/2 with 64-bit integer"),
        ("Bitwise AND, OR and XOR", "Given two integers A and B, print A&B, A|B, and A^B.", "Easy", "A and B", "Three space separated integers", "0 <= A, B <= 10^9", "5 3", "1 7 6", "Use bitwise operators & | ^"),
        ("Check Power of Two", "Determine if a positive integer N is an exact power of 2.", "Medium", "Integer N", "'YES' or 'NO'", "1 <= N <= 10^18", "16", "YES", "Bit trick: (N & (N - 1)) == 0")
    ]
    for idx, item in enumerate(cat1):
        problems_catalog.append({
            "topic": "Programming Fundamentals",
            "stage_id": 1,
            "title": item[0],
            "slug": item[0].lower().replace(" ", "-").replace(",", "").replace("'", ""),
            "difficulty": item[2],
            "statement": item[1],
            "input_format": item[3],
            "output_format": item[4],
            "constraints": item[5],
            "sample_input": item[6],
            "sample_output": item[7],
            "hint": item[8],
            "tags": ["fundamentals", "math", "basics"],
            "source": "ALGOKAV Core"
        })

    # Category 2: Arrays and Strings (20 problems)
    cat2 = [
        ("Array Elements Sum", "Given an array of N integers, find their total sum.", "Easy", "N followed by N integers", "Sum of array", "1 <= N <= 10^5", "4\n1 2 3 4", "10", "Iterate and maintain running sum in 64-bit integer"),
        ("Find Minimum and Maximum", "Find both minimum and maximum elements in an array.", "Easy", "N followed by N elements", "Min and Max separated by space", "1 <= N <= 10^5", "5\n3 1 9 4 2", "1 9", "Initialize min and max with first element"),
        ("Reverse an Array In-Place", "Reverse an array of size N without allocating a new array.", "Easy", "N elements", "Reversed elements space separated", "1 <= N <= 10^5", "4\n10 20 30 40", "40 30 20 10", "Two pointers: swap from both ends"),
        ("Running Prefix Sum", "Construct the prefix sum array P where P[i] = A[0] + ... + A[i].", "Easy", "N elements", "Prefix sum array", "1 <= N <= 10^5", "4\n1 2 3 4", "1 3 6 10", "P[i] = P[i-1] + A[i]"),
        ("Range Sum Queries", "Answer Q range sum queries for range [L, R] (1-indexed).", "Medium", "N and Q followed by array and Q query lines", "Q answers", "N, Q <= 10^5", "5 2\n2 4 5 7 8\n1 3\n2 5", "11\n24", "Use 1-indexed prefix sum array in O(1) per query"),
        ("Palindrome String Validator", "Determine if a string is a palindrome considering alphanumeric characters.", "Easy", "String S", "'YES' or 'NO'", "1 <= |S| <= 10^5", "racecar", "YES", "Check S[i] == S[N-1-i]"),
        ("Two Sum (Sorted Array)", "Find 1-based indices of two numbers that add up to target.", "Easy", "N and target, followed by sorted array", "Two indices", "2 <= N <= 10^5", "4 9\n2 7 11 15", "1 2", "Two pointers: left at start, right at end"),
        ("Remove Duplicates from Sorted Array", "Remove duplicates in-place and return the count of unique elements.", "Easy", "N elements", "Count of unique elements", "1 <= N <= 10^5", "6\n1 1 2 2 3 4", "4", "Fast and slow pointer technique"),
        ("Rotate Array by K Positions", "Right rotate the array of size N by K steps.", "Medium", "N and K followed by array", "Rotated array", "1 <= N <= 10^5, K <= 10^9", "5 2\n1 2 3 4 5", "4 5 1 2 3", "Reverse whole array, reverse first K, reverse remaining"),
        ("Maximum Subarray (Kadane's Algorithm)", "Find the maximum sum of a contiguous subarray.", "Medium", "N elements", "Maximum subarray sum", "1 <= N <= 2*10^5", "8\n-2 1 -3 4 -1 2 1 -5", "6", "Kadane's algorithm: curr = max(A[i], curr + A[i])"),
        ("Majority Element", "Find the element that appears more than floor(N/2) times.", "Medium", "N elements", "Majority element", "1 <= N <= 10^5", "7\n2 2 1 1 1 2 2", "2", "Boyer-Moore Voting Algorithm"),
        ("Merge Sorted Arrays", "Merge two sorted arrays of sizes N and M into a single sorted output.", "Easy", "N, M followed by two sorted arrays", "Merged sorted elements", "N, M <= 10^5", "3 3\n1 3 5\n2 4 6", "1 2 3 4 5 6", "Two pointers comparing smallest current element"),
        ("Valid Anagram", "Determine if string T is an anagram of string S.", "Easy", "Two strings S and T", "'YES' or 'NO'", "1 <= |S|, |T| <= 10^5", "anagram nagaram", "YES", "Count character frequencies with an array of size 26"),
        ("Longest Common Prefix", "Find the longest common prefix string amongst an array of strings.", "Easy", "N strings", "Common prefix string", "1 <= N <= 1000", "3\nflower flow flight", "fl", "Compare character by character across strings"),
        ("String Compression", "Compress repeated characters in string: 'aabbb' -> 'a2b3'.", "Medium", "String S", "Compressed string", "1 <= |S| <= 10^5", "aabcccccaaa", "a2b1c5a3", "Count consecutive identical characters"),
        ("Subarray with Given Sum", "Find start and end (1-based) of subarray with sum S in non-negative array.", "Medium", "N and S, followed by array", "L and R", "1 <= N <= 10^5", "5 12\n1 2 3 7 5", "2 4", "Sliding window with two pointers"),
        ("Next Permutation", "Rearrange numbers into lexicographically next greater permutation.", "Medium", "N elements", "Permutation elements", "1 <= N <= 10^5", "3\n1 2 3", "1 3 2", "Find pivot from right, swap with successor, reverse suffix"),
        ("Trapping Rainwater", "Compute how much water can be trapped between elevation bars.", "Hard", "N elevation heights", "Total water trapped", "1 <= N <= 10^5", "6\n0 1 0 2 1 0", "1", "Two pointers with left_max and right_max"),
        ("Longest Substring Without Repeating Characters", "Find the length of longest substring without duplicate chars.", "Medium", "String S", "Length integer", "1 <= |S| <= 10^5", "abcabcbb", "3", "Sliding window with last seen index map"),
        ("Product of Array Except Self", "Return array output where output[i] is product of all elements except A[i].", "Medium", "N elements", "N product integers", "2 <= N <= 10^5", "4\n1 2 3 4", "24 12 8 6", "Prefix products and suffix products in O(N)")
    ]
    for item in cat2:
        problems_catalog.append({
            "topic": "Arrays and Strings",
            "stage_id": 2,
            "title": item[0],
            "slug": item[0].lower().replace(" ", "-").replace("'", "").replace("(", "").replace(")", ""),
            "difficulty": item[2],
            "statement": item[1],
            "input_format": item[3],
            "output_format": item[4],
            "constraints": item[5],
            "sample_input": item[6],
            "sample_output": item[7],
            "hint": item[8],
            "tags": ["arrays", "strings", "two-pointers", "prefix-sum"],
            "source": "ALGOKAV Core"
        })

    # Category 3: Searching and Sorting (15 problems)
    cat3 = [
        ("Binary Search in Sorted Array", "Search for target value X in sorted array of size N.", "Easy", "N and X followed by array", "0-based index or -1", "1 <= N <= 10^5", "5 30\n10 20 30 40 50", "2", "Classic binary search: mid = low + (high-low)/2"),
        ("Find First and Last Position of Element", "Find starting and ending position of a target in sorted array.", "Medium", "N and target, followed by array", "Start and End indices", "1 <= N <= 10^5", "6 8\n5 7 7 8 8 10", "3 4", "Two binary searches: lower_bound and upper_bound"),
        ("Search in Rotated Sorted Array", "Search target in an array sorted in ascending order then rotated.", "Medium", "N and target, followed by array", "Index or -1", "1 <= N <= 10^5", "7 0\n4 5 6 7 0 1 2", "4", "Identify which half is sorted, then prune"),
        ("Find Peak Element", "Find an index i such that A[i] >= A[i-1] and A[i] >= A[i+1].", "Medium", "N elements", "Any peak index", "1 <= N <= 10^5", "4\n1 2 3 1", "2", "Binary search: if A[mid] < A[mid+1], peak lies right"),
        ("Square Root using Binary Search", "Compute floor of integer square root of N.", "Easy", "Integer N", "Floor sqrt(N)", "0 <= N <= 10^12", "16", "4", "Binary search range [0, 10^6]"),
        ("Bubble Sort Implementation", "Sort an array of size N using Bubble Sort and print comparison count.", "Easy", "N elements", "Sorted array", "1 <= N <= 1000", "4\n4 3 2 1", "1 2 3 4", "Compare adjacent elements and swap if out of order"),
        ("Insertion Sort Tracker", "Sort array using insertion sort and print array at each step.", "Easy", "N elements", "Final sorted array", "1 <= N <= 1000", "4\n12 11 13 5", "5 11 12 13", "Shift elements greater than key one position ahead"),
        ("Merge Sort Algorithm", "Sort array of N elements using Merge Sort.", "Medium", "N elements", "Sorted elements", "1 <= N <= 10^5", "5\n5 2 3 1 4", "1 2 3 4 5", "Divide into two halves, recursively sort and merge"),
        ("Quick Sort with Partitioning", "Sort array using Quick Sort with Lomuto or Hoare partition.", "Medium", "N elements", "Sorted array", "1 <= N <= 10^5", "6\n10 80 30 90 40 50", "10 30 40 50 80 90", "Choose pivot, partition elements smaller/larger"),
        ("Count Inversions in Array", "Count pairs (i, j) such that i < j and A[i] > A[j].", "Medium", "N elements", "Inversion count", "1 <= N <= 10^5", "5\n2 4 1 3 5", "3", "Modified merge sort counting cross inversions during merge"),
        ("Painter's Partition Problem", "Find minimum time to paint N boards with K painters.", "Hard", "N and K followed by board lengths", "Minimum time", "N, K <= 10^5", "4 2\n10 20 30 40", "60", "Binary search on answer space: predicate is_valid(max_time)"),
        ("Aggressive Cows (Spoj Classic)", "Place C cows in N stalls such that minimum distance between any two cows is maximized.", "Medium", "N and C, followed by stall coordinates", "Maximized minimum distance", "N, C <= 10^5", "5 3\n1 2 8 4 9", "3", "Binary search on distance: sort stalls first"),
        ("Book Allocation Problem", "Allocate N books to M students minimizing maximum pages allocated.", "Hard", "N and M, followed by pages array", "Minimum maximum pages", "N, M <= 10^5", "4 2\n12 34 67 90", "113", "Binary search on answer between max(A) and sum(A)"),
        ("K-th Smallest Element in Array", "Find the K-th smallest element in unsorted array.", "Medium", "N and K, followed by array", "K-th element", "1 <= N <= 10^5", "6 3\n7 10 4 3 20 15", "7", "Quickselect algorithm or min-heap"),
        ("Sort 0s, 1s, and 2s (Dutch National Flag)", "Sort array containing only 0, 1, and 2 in linear time and constant space.", "Medium", "N elements", "Sorted array", "1 <= N <= 10^5", "6\n2 0 2 1 1 0", "0 0 1 1 2 2", "Three pointers: low, mid, high")
    ]
    for item in cat3:
        problems_catalog.append({
            "topic": "Searching and Sorting",
            "stage_id": 3,
            "title": item[0],
            "slug": item[0].lower().replace(" ", "-").replace("'", "").replace("(", "").replace(")", ""),
            "difficulty": item[2],
            "statement": item[1],
            "input_format": item[3],
            "output_format": item[4],
            "constraints": item[5],
            "sample_input": item[6],
            "sample_output": item[7],
            "hint": item[8],
            "tags": ["binary-search", "sorting", "two-pointers"],
            "source": "ALGOKAV Core"
        })

    # Category 4: Recursion and Backtracking (10 problems)
    cat4 = [
        ("Recursive Power Function", "Compute A^B modulo 10^9+7 using binary exponentiation recursively.", "Medium", "A and B", "A^B mod 10^9+7", "1 <= A, B <= 10^18", "2 10", "1024", "power(A, B) = power(A, B/2)^2 * (A if B%2 else 1)"),
        ("Print All Subsequences of String", "Generate and print all 2^N subsequences of string in lexicographical order.", "Medium", "String S", "Subsequences line by line", "1 <= |S| <= 15", "ab", "a\nab\nb", "Include or exclude current character branch"),
        ("Generate All Permutations", "Given an array of distinct integers, return all possible permutations.", "Medium", "N integers", "Permutations", "1 <= N <= 8", "3\n1 2 3", "1 2 3\n1 3 2\n2 1 3\n2 3 1\n3 1 2\n3 2 1", "Swap elements at index with i from index to N-1"),
        ("Subset Sum Problem", "Check if there exists a subset of array whose sum equals target S.", "Medium", "N and S, followed by array", "'YES' or 'NO'", "1 <= N <= 20", "4 9\n3 34 4 12", "NO", "Recursion with take/skip branches"),
        ("N-Queens Problem", "Find the number of distinct solutions to place N non-attacking queens on NxN board.", "Hard", "Integer N", "Number of valid placements", "1 <= N <= 12", "4", "2", "Backtrack row by row with column and diagonal attack sets"),
        ("Sudoku Solver Check", "Validate if a given 9x9 Sudoku configuration is valid.", "Medium", "9 rows of 9 numbers", "'VALID' or 'INVALID'", "Standard 9x9", "5 3 . . 7 . . . .", "VALID", "Check rows, columns, and 3x3 boxes for duplicates"),
        ("Rat in a Maze", "Find all valid paths from (0,0) to (N-1,N-1) in a grid with blocked cells.", "Medium", "Grid size N and NxN matrix (1 open, 0 blocked)", "Sorted list of direction strings (D, L, R, U)", "1 <= N <= 5", "2\n1 1\n1 1", "DR RD", "DFS with visited matrix and directional backtracking"),
        ("Combination Sum", "Find all unique combinations in candidates where candidate numbers sum to target.", "Medium", "N and target, followed by candidates", "List of combinations", "1 <= N <= 30", "4 7\n2 3 6 7", "2 2 3\n7", "Allow choosing same candidate repeatedly until sum exceeded"),
        ("Word Search in 2D Board", "Determine if word exists in grid moving horizontally or vertically.", "Hard", "R, C and word, followed by grid", "'TRUE' or 'FALSE'", "R, C <= 6", "3 4 SEE\nA B C E\nS F C S\nA D E E", "TRUE", "Backtracking DFS with in-place cell marking"),
        ("Tower of Hanoi", "Print the minimum moves to transfer N disks from rod A to C using B.", "Easy", "Integer N", "List of moves 'Move disk X from Y to Z'", "1 <= N <= 10", "2", "Move disk 1 from A to B\nMove disk 2 from A to C\nMove disk 1 from B to C", "Recursive step: solve(N-1, A, C, B), move N to C, solve(N-1, B, A, C)")
    ]
    for item in cat4:
        problems_catalog.append({
            "topic": "Recursion and Backtracking",
            "stage_id": 4,
            "title": item[0],
            "slug": item[0].lower().replace(" ", "-").replace("'", "").replace("(", "").replace(")", ""),
            "difficulty": item[2],
            "statement": item[1],
            "input_format": item[3],
            "output_format": item[4],
            "constraints": item[5],
            "sample_input": item[6],
            "sample_output": item[7],
            "hint": item[8],
            "tags": ["recursion", "backtracking", "dfs"],
            "source": "ALGOKAV Core"
        })

    # Category 5: Basic Data Structures (Linked Lists, Stacks, Queues) (15 problems)
    cat5 = [
        ("Reverse a Singly Linked List", "Reverse a singly linked list and output new order.", "Easy", "N values of list", "Reversed list", "1 <= N <= 10^5", "5\n1 2 3 4 5", "5 4 3 2 1", "Three pointers: prev, curr, next"),
        ("Detect Cycle in Linked List", "Determine if a linked list contains a cycle using Floyd's Tortoise and Hare.", "Medium", "N elements and pos of loop", "'CYCLE' or 'NO CYCLE'", "1 <= N <= 10^5", "4 1\n3 2 0 -4", "CYCLE", "Slow pointer advances 1 step, fast advances 2"),
        ("Find Middle of Linked List", "Return the middle node value of linked list.", "Easy", "N elements", "Middle element", "1 <= N <= 10^5", "5\n1 2 3 4 5", "3", "Fast moves 2x speed of slow"),
        ("Valid Parentheses", "Given string containing '()[]{}', determine if input string is valid.", "Easy", "String S", "'VALID' or 'INVALID'", "1 <= |S| <= 10^5", "{[()]}", "VALID", "Use LIFO stack: push openers, match closers"),
        ("Next Greater Element", "For each element in array, find first greater element to its right.", "Medium", "N elements", "Next greater array with -1 if none", "1 <= N <= 10^5", "4\n4 5 2 25", "5 25 25 -1", "Monotonic decreasing stack from right to left"),
        ("Largest Rectangle in Histogram", "Find area of largest rectangle in histogram bars of varying heights.", "Hard", "N bar heights", "Maximum rectangular area", "1 <= N <= 10^5", "6\n2 1 5 6 2 3", "10", "Monotonic increasing stack tracking indices"),
        ("Min Stack Implementation", "Design a stack that supports push, pop, top, and getMin in O(1).", "Medium", "Operations sequence", "Results of getMin calls", "1 <= Q <= 10^5", "push 2, push 0, push 3, getMin", "0", "Keep second stack of minimums or store diffs"),
        ("Implement Queue using Stacks", "Implement FIFO queue operations using two LIFO stacks.", "Easy", "Operations", "Dequeued elements", "1 <= Q <= 10^5", "enqueue 1, enqueue 2, dequeue", "1", "In-stack for push, out-stack for pop"),
        ("Sliding Window Maximum", "Given array and window size K, return maximum in each window.", "Hard", "N and K, followed by array", "List of maximums", "1 <= N <= 10^5", "8 3\n1 3 -1 -3 5 3 6 7", "3 3 5 5 6 7", "Monotonic deque storing indices of decreasing elements"),
        ("Evaluate Reverse Polish Notation", "Evaluate the value of an arithmetic expression in RPN (postfix).", "Medium", "Tokens list", "Integer evaluation", "1 <= tokens <= 10^4", "4\n2 1 + 3 *", "9", "Stack: push numbers, pop two on operator"),
        ("Stock Span Problem", "Find consecutive days before current day with stock price <= current.", "Medium", "N stock prices", "Spans array", "1 <= N <= 10^5", "7\n100 80 60 70 60 75 85", "1 1 1 2 1 4 6", "Monotonic stack storing indices of strictly greater prior prices"),
        ("LRU Cache Operations", "Design a Least Recently Used (LRU) cache with capacity K.", "Hard", "Capacity and operations", "Output of get queries", "1 <= Q <= 10^5", "cap 2, put 1 1, put 2 2, get 1", "1", "Hash map paired with Doubly Linked List"),
        ("Merge Two Sorted Linked Lists", "Merge two sorted lists into one continuous sorted list.", "Easy", "Two lists sizes and values", "Merged list", "N, M <= 10^5", "3 3\n1 2 4\n1 3 4", "1 1 2 3 4 4", "Dummy head pointer with pointer comparison"),
        ("Circular Queue Array Implementation", "Implement circular queue with fixed size and modular index wrap.", "Medium", "Operations", "Success status", "Size <= 1000", "enqueue 10, enqueue 20, dequeue", "10", "front = (front + 1) % size"),
        ("Asteroid Collision", "Find state of asteroids after collisions where positive move right, negative left.", "Medium", "N asteroids", "Remaining asteroids", "1 <= N <= 10^4", "3\n5 10 -5", "5 10", "Stack simulation checking sign transitions")
    ]
    for item in cat5:
        problems_catalog.append({
            "topic": "Basic Data Structures",
            "stage_id": 5,
            "title": item[0],
            "slug": item[0].lower().replace(" ", "-").replace("'", "").replace("(", "").replace(")", ""),
            "difficulty": item[2],
            "statement": item[1],
            "input_format": item[3],
            "output_format": item[4],
            "constraints": item[5],
            "sample_input": item[6],
            "sample_output": item[7],
            "hint": item[8],
            "tags": ["linked-list", "stack", "queue", "monotonic-stack"],
            "source": "ALGOKAV Core"
        })

    # Category 6: Trees, Graphs and Hashing (10 problems)
    cat6 = [
        ("Binary Tree Level Order Traversal", "Given binary tree, return level by level traversal of nodes.", "Medium", "Level order tree array", "Nodes level by level", "1 <= N <= 10^4", "3 9 20 null null 15 7", "3\n9 20\n15 7", "BFS queue maintaining level size"),
        ("Maximum Depth of Binary Tree", "Find maximum distance from root to leaf node.", "Easy", "Tree representation", "Max depth integer", "1 <= N <= 10^4", "3 9 20 null null 15 7", "3", "1 + max(depth(left), depth(right))"),
        ("Validate Binary Search Tree", "Determine if a binary tree is a valid BST (left < root < right).", "Medium", "Tree representation", "'YES' or 'NO'", "1 <= N <= 10^4", "2 1 3", "YES", "In-order traversal is strictly increasing"),
        ("Lowest Common Ancestor in BST", "Find the LCA of two specified nodes in a BST.", "Medium", "Tree and two nodes P, Q", "LCA value", "1 <= N <= 10^4", "6 2 8 0 4 7 9, P=2 Q=8", "6", "If both < root go left; if both > root go right; else root is LCA"),
        ("Breadth First Search in Graph", "Print BFS traversal of an undirected graph starting from vertex 0.", "Easy", "V, E followed by edges", "BFS order", "V <= 10^4, E <= 10^5", "5 4\n0 1\n0 2\n1 3\n2 4", "0 1 2 3 4", "Queue with visited array"),
        ("Depth First Search in Graph", "Print DFS traversal of connected graph starting from vertex 0.", "Easy", "V, E followed by edges", "DFS order", "V <= 10^4, E <= 10^5", "4 3\n0 1\n1 2\n2 3", "0 1 2 3", "Recursive DFS or explicit stack"),
        ("Detect Cycle in Undirected Graph", "Determine if an undirected graph contains any cycles.", "Medium", "V, E followed by edges", "'CYCLE' or 'NO CYCLE'", "V <= 10^4, E <= 10^5", "3 3\n0 1\n1 2\n2 0", "CYCLE", "DFS: if neighbor visited and not parent, cycle exists"),
        ("Topological Sort (Kahn's Algorithm)", "Find valid topological ordering of vertices in Directed Acyclic Graph.", "Medium", "V, E followed by directed edges", "Topological order", "V <= 10^4, E <= 10^5", "4 3\n0 1\n1 2\n2 3", "0 1 2 3", "Compute in-degrees, push 0 in-degree nodes to queue"),
        ("Number of Connected Components", "Count connected components in an undirected graph.", "Medium", "V, E followed by edges", "Component count", "V <= 10^4, E <= 10^5", "5 3\n0 1\n1 2\n3 4", "2", "Iterate 0 to V-1, launch BFS/DFS if unvisited"),
        ("Longest Consecutive Sequence (Hashing)", "Find length of longest consecutive elements sequence in unsorted array in O(N).", "Medium", "N elements", "Max length", "1 <= N <= 10^5", "6\n100 4 200 1 3 2", "4", "Put in hash set; only start streak from x if (x-1) not in set")
    ]
    for item in cat6:
        problems_catalog.append({
            "topic": "Trees, Graphs and Hashing",
            "stage_id": 6,
            "title": item[0],
            "slug": item[0].lower().replace(" ", "-").replace("'", "").replace("(", "").replace(")", ""),
            "difficulty": item[2],
            "statement": item[1],
            "input_format": item[3],
            "output_format": item[4],
            "constraints": item[5],
            "sample_input": item[6],
            "sample_output": item[7],
            "hint": item[8],
            "tags": ["tree", "graph", "bfs", "dfs", "hash-table"],
            "source": "ALGOKAV Core"
        })

    # Category 7: Advanced Algorithms & DP (15 problems, with AlgoZenith inspired CP problems)
    cat7 = [
        ("0/1 Knapsack Problem", "Maximize value of items within weight capacity W.", "Medium", "N and W, followed by weights and values", "Maximum value", "N <= 1000, W <= 1000", "3 4\n1 2 3\n10 15 40", "55", "DP state: dp[w] = max(dp[w], dp[w - wt[i]] + val[i])"),
        ("Longest Common Subsequence", "Find length of longest subsequence present in both strings S1 and S2.", "Medium", "Two strings S1 and S2", "LCS length", "1 <= |S1|, |S2| <= 1000", "abcde ace", "3", "dp[i][j] = 1 + dp[i-1][j-1] if match else max(dp[i-1][j], dp[i][j-1])"),
        ("Longest Increasing Subsequence (O(N log N))", "Find length of LIS in array.", "Medium", "N elements", "LIS length", "1 <= N <= 10^5", "6\n10 9 2 5 3 7 101", "4", "Maintain tails array and use std::lower_bound"),
        ("Coin Change (Minimum Coins)", "Find fewest coins needed to make up amount A with given coin denominations.", "Medium", "N and A, followed by coin values", "Fewest coins or -1", "N <= 100, A <= 10^4", "3 11\n1 2 5", "3", "dp[i] = min(dp[i], dp[i - coin] + 1)"),
        ("Matrix Chain Multiplication", "Find most efficient way to multiply sequence of matrices.", "Hard", "N matrices dimensions array", "Min scalar multiplications", "N <= 100", "4\n10 30 5 60", "4500", "Interval DP: dp[i][j] = min over k of (dp[i][k] + dp[k+1][j] + cost)"),
        ("Dijkstra's Shortest Path", "Find shortest path from source vertex 0 to all vertices with non-negative edge weights.", "Medium", "V, E followed by u v w", "Distances array", "V <= 10^4, E <= 10^5", "4 4\n0 1 1\n0 2 4\n1 2 2\n2 3 1", "0 1 3 4", "Priority queue with (dist, node) min-heap"),
        ("Disjoint Set Union (DSU with Path Compression)", "Implement DSU to detect cycles and answer connectivity queries in O(alpha(N)).", "Medium", "N elements and Q queries (UNION or FIND)", "Connectivity answers", "N, Q <= 10^5", "3 2\nunion 1 2\nfind 1 2", "YES", "Parent array with rank/size optimization"),
        ("Kruskal's Minimum Spanning Tree", "Find total weight of MST in connected weighted graph.", "Medium", "V, E followed by edges u v w", "MST total weight", "V <= 10^4, E <= 10^5", "4 5\n0 1 10\n0 2 6\n0 3 5\n1 3 15\n2 3 4", "19", "Sort edges by weight, add via DSU if no cycle created"),
        ("Segment Tree (Range Sum Query & Point Update)", "Build Segment Tree to answer range sums and point updates in O(log N).", "Hard", "N and Q queries", "Answers to sum queries", "N, Q <= 10^5", "4 2\n1 3 5 7\nquery 1 3\nupdate 2 6", "9", "Tree array of size 4N with recursive query and update"),
        ("Fenwick Tree (Binary Indexed Tree)", "Implement BIT for prefix frequency queries and point updates.", "Medium", "N elements and Q queries", "Prefix sums", "N, Q <= 10^5", "5 2\n2 1 1 3 2\nsum 3\nadd 1 5", "4", "Index update using i += (i & -i)"),
        ("Trie Prefix Tree Implementation", "Insert words and search prefix matches in O(|word|).", "Medium", "Word list and queries", "Search results", "Total chars <= 10^5", "insert apple, search app, search apple", "true true", "26-ary tree node with is_end_of_word flag"),
        ("AlgoZenith: Subarray XOR Zero Count", "Count number of subarrays whose bitwise XOR sum equals zero.", "Hard", "N elements", "Count of zero-XOR subarrays", "1 <= N <= 2*10^5", "4\n4 2 2 4", "2", "Prefix XOR frequencies with hash map"),
        ("AlgoZenith: Tree Diameter (Two DFS)", "Find longest path between any two nodes in an unweighted tree.", "Medium", "N-1 tree edges", "Diameter length", "1 <= N <= 10^5", "4\n1 2\n2 3\n2 4", "2", "Run DFS from arbitrary node to find furthest node U, then DFS from U"),
        ("AlgoZenith: Distinct Elements in Range Queries (Mo's Algorithm)", "Answer Q offline range queries counting distinct elements in range [L, R].", "Hard", "N, Q followed by array and Q ranges", "Q count answers", "N, Q <= 10^5", "5 2\n1 1 2 1 3\n1 3\n2 5", "2\n3", "Sort queries by block L/sqrt(N) and R, maintain frequency window"),
        ("AlgoZenith: Bitmask DP - Travelling Salesperson", "Find minimum weight Hamiltonian cycle visiting every city exactly once.", "Hard", "N cities and distance matrix", "Minimum cycle cost", "N <= 16", "4\n0 10 15 20\n10 0 35 25\n15 35 0 30\n20 25 30 0", "80", "dp[mask][u] = min(dp[mask ^ (1<<v)][v] + dist[v][u])")
    ]
    for item in cat7:
        problems_catalog.append({
            "topic": "Advanced Algorithms",
            "stage_id": 8,
            "title": item[0],
            "slug": item[0].lower().replace(" ", "-").replace("'", "").replace("(", "").replace(")", "").replace(":", ""),
            "difficulty": item[2],
            "statement": item[1],
            "input_format": item[3],
            "output_format": item[4],
            "constraints": item[5],
            "sample_input": item[6],
            "sample_output": item[7],
            "hint": item[8],
            "tags": ["dp", "graphs", "trees", "data-structures", "advanced-cp"],
            "source": "AlgoZenith Advanced Track" if "AlgoZenith" in item[0] else "ALGOKAV Core"
        })

    print(f"Total problems prepared: {len(problems_catalog)}")

    # Add all problems to database
    for idx, p in enumerate(problems_catalog):
        sample_cases_json = json.dumps([{
            "input": p["sample_input"],
            "output": p["sample_output"],
            "explanation": f"Input '{p['sample_input']}' produces optimal output '{p['sample_output']}'."
        }])
        
        hidden_cases_json = json.dumps([
            {"input": p["sample_input"], "output": p["sample_output"]}
        ])

        hints_json = json.dumps([
            f"Approach hint: {p['hint']}",
            f"Observe constraints: {p['constraints']}. Choose appropriate time complexity."
        ])

        editorial_text = f"""### Optimal Solution Strategy

**Topic**: {p['topic']} | **Difficulty**: {p['difficulty']}

#### Key Idea:
{p['hint']}

#### Complexity Analysis:
- **Time Complexity**: Optimal polynomial or logarithmic time meeting constraints: `{p['constraints']}`.
- **Space Complexity**: Efficient auxiliary memory.

#### Implementation Notes:
Always handle edge cases such as single-element inputs or maximum boundary values.
"""
        prob_obj = Problem(
            slug=p["slug"],
            title=p["title"],
            topic=p["topic"],
            stage_id=p["stage_id"],
            difficulty=p["difficulty"],
            acceptance_rate=78.5 if p["difficulty"] == "Easy" else (54.2 if p["difficulty"] == "Medium" else 31.8),
            statement=p["statement"],
            input_format=p["input_format"],
            output_format=p["output_format"],
            constraints=p["constraints"],
            sample_cases=sample_cases_json,
            hidden_test_cases=hidden_cases_json,
            hints=hints_json,
            editorial=editorial_text,
            tags=json.dumps(p["tags"]),
            prerequisites=json.dumps(["Basic syntax"]),
            source_attribution=p["source"],
            order_index=idx + 1
        )
        db.add(prob_obj)

    db.commit()

    # 5. Populate Initial User Progress and Topic Benchmarks
    topic_breakdown = [
        ("Programming Fundamentals", 14, 15, 93.3, "Master", False),
        ("Arrays and Strings", 12, 20, 75.0, "Proficient", False),
        ("Searching and Sorting", 6, 15, 60.0, "Apprentice", False),
        ("Recursion and Backtracking", 3, 10, 42.0, "Apprentice", True), # Weakness Detector flagged!
        ("Basic Data Structures", 4, 15, 50.0, "Apprentice", False),
        ("Trees, Graphs and Hashing", 2, 10, 35.0, "Rookie", True), # Weakness Detector flagged!
        ("Advanced Algorithms", 1, 15, 20.0, "Rookie", False),
    ]

    for topic_name, solved, total, acc, mastery, needs_rev in topic_breakdown:
        prog = UserProgress(
            user_id=demo_user.id,
            topic=topic_name,
            solved_count=solved,
            attempted_count=solved + (3 if needs_rev else 1),
            total_count=total,
            accuracy=acc,
            mastery_level=mastery,
            needs_revision=needs_rev
        )
        db.add(prog)

    # 6. Add initial sample submissions
    p1 = db.query(Problem).filter_by(slug="say-hello-to-algokav").first()
    if p1:
        sub1 = UserSubmission(
            user_id=demo_user.id,
            problem_id=p1.id,
            code="""#include <iostream>
#include <string>
using namespace std;

int main() {
    string name;
    if (cin >> name) {
        cout << "Welcome to ALGOKAV, " << name << "!" << endl;
    }
    return 0;
}""",
            language="cpp",
            verdict="Accepted",
            execution_time_ms=12,
            memory_kb=1024,
            passed_cases=1,
            total_cases=1,
            submitted_at=datetime.utcnow()
        )
        db.add(sub1)

    db.commit()
    print("Database seeding completed successfully with 100 problems, 8 roadmap stages, and initial progress stats!")
    db.close()

if __name__ == "__main__":
    seed_database()
