"""Study material for every algorithm and data structure.

This is plain data (no Streamlit), so tests can check that every topic is
complete and that the worked examples match the project's real code.
Complexity numbers are NOT stored here; the page reads them from
``utils/complexity.py`` so there is a single source of truth.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Topic:
    """Everything the Learning page shows for one topic."""

    name: str
    category: str
    definition: str
    steps: tuple[str, ...]
    example: str
    pseudocode: str
    applications: tuple[str, ...]
    interview: tuple[tuple[str, str], ...]  # (question, answer) pairs
    source: str
    example_input: tuple[float, ...] | None = None
    example_target: float | None = None      # searching topics only
    example_output: tuple[float, ...] | int | None = None


SORTING = "Sorting"
SEARCHING = "Searching"
STRUCTURES = "Data Structures"

_TOPICS = [
    Topic(
        name="Bubble Sort", category=SORTING,
        definition="Bubble Sort repeatedly walks through the list, compares neighbouring items "
                   "and swaps them if they are in the wrong order. Large values 'bubble' towards "
                   "the end, one per pass.",
        steps=(
            "Start at the beginning and compare the first two items.",
            "If the left item is bigger, swap them.",
            "Move one position right and repeat until the end of the unsorted part. The biggest "
            "value there is now in its final place.",
            "Repeat the pass over a slightly shorter unsorted part.",
            "Stop early if a whole pass makes no swaps: the list is already sorted.",
        ),
        example="Sort [5, 2, 4, 1].\n"
                "Pass 1: 5 is swapped past 2, 4 and 1 → [2, 4, 1, 5].\n"
                "Pass 2: 4 is swapped past 1 → [2, 1, 4, 5].\n"
                "Pass 3: 2 is swapped past 1 → [1, 2, 4, 5].\n"
                "Result: [1, 2, 4, 5]  (6 comparisons, 5 swaps)",
        pseudocode="for end from n-1 down to 1:\n"
                   "    swapped = false\n"
                   "    for j from 0 to end-1:\n"
                   "        if a[j] > a[j+1]:\n"
                   "            swap a[j] and a[j+1]\n"
                   "            swapped = true\n"
                   "    if not swapped: stop",
        applications=(
            "Teaching the ideas of comparing, swapping and loop invariants.",
            "Quickly checking whether a small list is already sorted (one pass, no swaps).",
            "Tiny data sets where simple code matters more than speed. It is rarely used in "
            "production.",
        ),
        interview=(
            ("Why is Bubble Sort O(n) in the best case?",
             "With the early-exit check, an already sorted list needs one pass with no swaps, "
             "which is n - 1 comparisons."),
            ("Is Bubble Sort stable?",
             "Yes. It only swaps when the left item is strictly greater, so equal items never "
             "change order."),
            ("How many swaps does it make on a reversed list?",
             "n(n-1)/2, the maximum, because every pair is out of order."),
            ("Why is it rarely used in practice?",
             "It does O(n²) comparisons and many swaps on typical data, so it is far slower "
             "than O(n log n) algorithms on anything but tiny inputs."),
        ),
        source="algorithms/sorting.py: bubble_sort_steps",
        example_input=(5, 2, 4, 1), example_output=(1, 2, 4, 5),
    ),
    Topic(
        name="Selection Sort", category=SORTING,
        definition="Selection Sort splits the list into a sorted part (left) and an unsorted "
                   "part (right). Each round it selects the smallest unsorted value and swaps "
                   "it into place.",
        steps=(
            "The sorted part starts empty.",
            "Scan the unsorted part to find the smallest value.",
            "Swap it with the first unsorted item.",
            "The sorted part is now one item longer. Repeat until one item is left.",
        ),
        example="Sort [64, 25, 12, 22, 11].\n"
                "Smallest is 11 → swap with 64 → [11, 25, 12, 22, 64].\n"
                "Smallest of the rest is 12 → swap with 25 → [11, 12, 25, 22, 64].\n"
                "Smallest of the rest is 22 → swap with 25 → [11, 12, 22, 25, 64].\n"
                "25 is already the smallest of the last two, so no swap is needed.\n"
                "Result: [11, 12, 22, 25, 64]",
        pseudocode="for i from 0 to n-2:\n"
                   "    min_index = i\n"
                   "    for j from i+1 to n-1:\n"
                   "        if a[j] < a[min_index]:\n"
                   "            min_index = j\n"
                   "    if min_index != i:\n"
                   "        swap a[i] and a[min_index]",
        applications=(
            "Situations where writing to memory is expensive: it makes at most n - 1 swaps.",
            "Small lists where simplicity matters.",
            "Teaching the 'find the minimum, place it' idea.",
        ),
        interview=(
            ("Is Selection Sort stable?",
             "Not in its usual swap-based form. Sorting [2a, 2b, 1] swaps 2a with 1, giving "
             "[1, 2b, 2a], so the equal items change order."),
            ("What is its best-case time?",
             "Still O(n²). It always scans the whole unsorted part, even if the list is sorted."),
            ("What is the maximum number of swaps?",
             "n - 1, which is why it is useful when swaps are costly."),
        ),
        source="algorithms/sorting.py: selection_sort_steps",
        example_input=(64, 25, 12, 22, 11), example_output=(11, 12, 22, 25, 64),
    ),
    Topic(
        name="Insertion Sort", category=SORTING,
        definition="Insertion Sort builds the sorted list one item at a time. It takes the next "
                   "item and slides it left until it sits in the right place, like sorting "
                   "playing cards in your hand.",
        steps=(
            "Treat the first item as a sorted list of one.",
            "Take the next item.",
            "Move it left past every larger item until it reaches its correct position.",
            "Repeat for every remaining item.",
        ),
        example="Sort [7, 3, 5, 1].\n"
                "Insert 3 → [3, 7, 5, 1].\n"
                "Insert 5 → [3, 5, 7, 1].\n"
                "Insert 1 → it moves past 7, 5 and 3 → [1, 3, 5, 7].\n"
                "Result: [1, 3, 5, 7]",
        pseudocode="for i from 1 to n-1:\n"
                   "    j = i\n"
                   "    while j > 0 and a[j-1] > a[j]:\n"
                   "        swap a[j-1] and a[j]\n"
                   "        j = j - 1",
        applications=(
            "Small arrays and nearly sorted data, where it is very fast.",
            "Hybrid algorithms: Timsort (used by Python's built-in sort) uses an insertion "
            "sort variant on short runs.",
            "Online sorting: values can be inserted as they arrive.",
        ),
        interview=(
            ("When is Insertion Sort the best choice?",
             "For small or nearly sorted inputs. Each item only moves a few places, so it "
             "approaches O(n)."),
            ("What is its best case?",
             "An already sorted list: one comparison per item, n - 1 in total, O(n)."),
            ("Is it stable?", "Yes, because it stops moving an item once the left neighbour is "
                              "not strictly greater."),
        ),
        source="algorithms/sorting.py: insertion_sort_steps",
        example_input=(7, 3, 5, 1), example_output=(1, 3, 5, 7),
    ),
    Topic(
        name="Merge Sort", category=SORTING,
        definition="Merge Sort is a divide-and-conquer algorithm. It splits the list in half, "
                   "sorts each half, then merges the two sorted halves into one sorted list.",
        steps=(
            "If the list has 0 or 1 items it is already sorted.",
            "Split the list into a left half and a right half.",
            "Sort each half by applying the same method recursively.",
            "Merge: repeatedly compare the front items of both halves and take the smaller one. "
            "When one half is empty, append the rest of the other.",
        ),
        example="Sort [38, 27, 43, 3].\n"
                "Split into [38, 27] and [43, 3].\n"
                "Sort the halves → [27, 38] and [3, 43].\n"
                "Merge: take 3, then 27, then 38, then 43.\n"
                "Result: [3, 27, 38, 43]",
        pseudocode="merge_sort(a):\n"
                   "    if length(a) <= 1: return a\n"
                   "    left  = merge_sort(first half of a)\n"
                   "    right = merge_sort(second half of a)\n"
                   "    return merge(left, right)\n"
                   "\n"
                   "merge(left, right):\n"
                   "    result = empty list\n"
                   "    while left and right both have items:\n"
                   "        take the smaller front item (left wins ties) into result\n"
                   "    append whatever remains\n"
                   "    return result",
        applications=(
            "Sorting linked lists and data too big for memory (external sorting).",
            "Whenever a guaranteed O(n log n) time and a stable sort are needed.",
            "Timsort, used by Python's built-in sort, merges already sorted runs.",
        ),
        interview=(
            ("Why is Merge Sort always O(n log n)?",
             "Halving gives about log₂ n levels, and the merges on each level touch every item "
             "once, which is O(n) work per level."),
            ("What is its space complexity?",
             "O(n) auxiliary space for the merged output."),
            ("How does it stay stable?",
             "When two items are equal, the merge takes the one from the left half first."),
            ("When would you prefer it over Quick Sort?",
             "When you need a worst-case guarantee, stability, or are sorting a linked list "
             "or external data."),
        ),
        source="algorithms/sorting.py: merge_sort_steps",
        example_input=(38, 27, 43, 3), example_output=(3, 27, 38, 43),
    ),
    Topic(
        name="Quick Sort", category=SORTING,
        definition="Quick Sort picks a pivot value, moves smaller items to its left and larger "
                   "items to its right, then sorts the two sides the same way.",
        steps=(
            "Choose a pivot (this project uses the last item).",
            "Partition: scan the other items and move every item smaller than the pivot to the "
            "left side.",
            "Swap the pivot into the gap between the two sides. It is now in its final position.",
            "Repeat the process on the left side and on the right side.",
        ),
        example="Sort [10, 7, 8, 9, 1, 5] with pivot 5.\n"
                "Only 1 is smaller than 5, so partitioning gives [1, 5, 8, 9, 10, 7].\n"
                "5 is now in its final place. Repeat on [1] and on [8, 9, 10, 7].\n"
                "Result: [1, 5, 7, 8, 9, 10]",
        pseudocode="quick_sort(a, low, high):\n"
                   "    if low < high:\n"
                   "        p = partition(a, low, high)\n"
                   "        quick_sort(a, low, p - 1)\n"
                   "        quick_sort(a, p + 1, high)\n"
                   "\n"
                   "partition(a, low, high):\n"
                   "    pivot = a[high]\n"
                   "    boundary = low\n"
                   "    for j from low to high - 1:\n"
                   "        if a[j] < pivot:\n"
                   "            swap a[j] and a[boundary]\n"
                   "            boundary = boundary + 1\n"
                   "    swap a[boundary] and a[high]\n"
                   "    return boundary",
        applications=(
            "General-purpose in-memory sorting: it is fast in practice and cache friendly.",
            "Introsort, used by C++'s std::sort, starts as Quick Sort and falls back to Heap "
            "Sort if the recursion gets too deep.",
            "Quickselect, a related method for finding the k-th smallest item.",
        ),
        interview=(
            ("What is Quick Sort's worst case and when does it happen?",
             "O(n²). With a last-item pivot it happens on already sorted or reversed input, "
             "because every partition splits off just one item."),
            ("How can the worst case be avoided?",
             "Choose the pivot randomly or use median-of-three, so bad splits become unlikely."),
            ("Is Quick Sort stable?", "No. Partition swaps can move equal items past each other."),
            ("What is its space complexity?",
             "O(log n) for the recursion or an explicit stack, provided the smaller side is "
             "handled first (as in this project)."),
        ),
        source="algorithms/sorting.py: quick_sort_steps (iterative, with an explicit stack)",
        example_input=(10, 7, 8, 9, 1, 5), example_output=(1, 5, 7, 8, 9, 10),
    ),
    Topic(
        name="Heap Sort", category=SORTING,
        definition="Heap Sort turns the list into a max-heap (every parent is at least as big as "
                   "its children), then repeatedly moves the biggest item to the end.",
        steps=(
            "Rearrange the array into a max-heap. The children of index i are 2i + 1 and 2i + 2.",
            "Swap the root (the largest item) with the last item of the heap.",
            "Shrink the heap by one. The largest item is now in its final position.",
            "Sift the new root down until the heap property is restored.",
            "Repeat until the heap has one item.",
        ),
        example="Sort [4, 10, 3, 5, 1].\n"
                "Build the max-heap → [10, 5, 3, 4, 1].\n"
                "Swap the root with the last item → [1, 5, 3, 4, 10], then sift 1 down → "
                "[5, 4, 3, 1, 10].\n"
                "Keep swapping the root to the end and sifting down.\n"
                "Result: [1, 3, 4, 5, 10]",
        pseudocode="build a max-heap from a\n"
                   "for end from n-1 down to 1:\n"
                   "    swap a[0] and a[end]\n"
                   "    sift_down(a, 0, end)\n"
                   "\n"
                   "sift_down(a, root, size):\n"
                   "    loop:\n"
                   "        largest = root\n"
                   "        left = 2*root + 1; right = left + 1\n"
                   "        if left < size and a[left] > a[largest]: largest = left\n"
                   "        if right < size and a[right] > a[largest]: largest = right\n"
                   "        if largest == root: stop\n"
                   "        swap a[root] and a[largest]\n"
                   "        root = largest",
        applications=(
            "Priority queues: the heap data structure behind Heap Sort is used to always get "
            "the largest or smallest item quickly.",
            "Memory-limited systems that need a guaranteed O(n log n) bound with O(1) extra space.",
            "Finding the top-k items in a large data set.",
        ),
        interview=(
            ("Why is Heap Sort in place?",
             "The heap is stored inside the array itself, so only a few extra variables are used."),
            ("Is it stable?", "No. Swapping the root with the last item can reorder equal values."),
            ("Why is it often slower than Quick Sort in practice?",
             "It jumps around memory, which is cache unfriendly, and usually makes more "
             "comparisons."),
            ("How do you find a node's parent and children in an array heap?",
             "Children of index i are 2i + 1 and 2i + 2; the parent of i is (i - 1) // 2."),
        ),
        source="algorithms/sorting.py: heap_sort_steps",
        example_input=(4, 10, 3, 5, 1), example_output=(1, 3, 4, 5, 10),
    ),
    Topic(
        name="Linear Search", category=SEARCHING,
        definition="Linear Search checks every item in order, from the first, until it finds the "
                   "target or runs out of items.",
        steps=(
            "Start at index 0.",
            "Compare the current item with the target.",
            "If they match, return the index.",
            "Otherwise move to the next index.",
            "If the end is reached, the target is not in the list.",
        ),
        example="Find 15 in [4, 8, 15, 16, 23, 42].\n"
                "Check 4, 8, then 15: a match.\n"
                "Result: found at index 2 after 3 comparisons.",
        pseudocode="for i from 0 to n-1:\n"
                   "    if a[i] == target:\n"
                   "        return i\n"
                   "return not found",
        applications=(
            "Unsorted data, where nothing faster is possible without extra work.",
            "Small lists, or a single search where sorting first would cost more than scanning.",
            "Linked lists, which do not allow jumping straight to the middle.",
        ),
        interview=(
            ("When is Linear Search better than Binary Search?",
             "When the data is unsorted, very small, or searched only once, because sorting "
             "first costs O(n log n)."),
            ("What are its best and worst cases?",
             "Best O(1): the target is first. Worst O(n): the target is last or missing."),
            ("Does it work on a linked list?",
             "Yes, it only needs to walk from one item to the next."),
        ),
        source="algorithms/searching.py: linear_search_steps",
        example_input=(4, 8, 15, 16, 23, 42), example_target=15, example_output=2,
    ),
    Topic(
        name="Binary Search", category=SEARCHING,
        definition="Binary Search finds a target in a SORTED list by repeatedly looking at the "
                   "middle item and discarding the half that cannot contain the target.",
        steps=(
            "Set low to the first index and high to the last index.",
            "Look at the middle index.",
            "If the middle item is the target, you are done.",
            "If the target is larger, discard the left half (low = mid + 1); if smaller, "
            "discard the right half (high = mid - 1).",
            "Repeat while low <= high. If the range becomes empty, the target is missing.",
        ),
        example="Find 82 in [3, 9, 10, 27, 38, 43, 82].\n"
                "Middle is 27 (index 3). 82 is larger, so keep indices 4 to 6.\n"
                "Middle is 43 (index 5). 82 is larger, so keep index 6.\n"
                "Middle is 82: a match.\n"
                "Result: found at index 6 after 3 comparisons.",
        pseudocode="low = 0; high = n - 1\n"
                   "while low <= high:\n"
                   "    mid = (low + high) // 2\n"
                   "    if a[mid] == target: return mid\n"
                   "    if a[mid] < target: low = mid + 1\n"
                   "    else: high = mid - 1\n"
                   "return not found",
        applications=(
            "Looking up values in sorted data, such as a dictionary or a sorted ID list.",
            "Finding where to insert a value into a sorted list (Python's bisect module).",
            "git bisect, which binary searches through commits to find which one broke something.",
        ),
        interview=(
            ("Why must the data be sorted?",
             "Each step throws away half the list based on one comparison. That only makes "
             "sense if everything on one side is smaller and everything on the other is larger."),
            ("Why is it O(log n)?",
             "The search range halves every step, so at most about log₂ n steps are needed. "
             "A million items need about 20."),
            ("What are common bugs?",
             "Off-by-one errors: the loop condition should be low <= high, and the bounds must "
             "move to mid + 1 or mid - 1. In languages with fixed-size integers, compute "
             "mid as low + (high - low) // 2 to avoid overflow."),
            ("Is it worth sorting just to search once?",
             "No. Sorting costs O(n log n), more than a single O(n) scan. It pays off when "
             "you search many times."),
        ),
        source="algorithms/searching.py: binary_search_steps",
        example_input=(3, 9, 10, 27, 38, 43, 82), example_target=82, example_output=6,
    ),
    Topic(
        name="Stack", category=STRUCTURES,
        definition="A stack is a collection where the last item added is the first one removed "
                   "(LIFO: Last In, First Out), like a pile of plates.",
        steps=(
            "push(x): place x on top of the stack.",
            "pop(): remove and return the top item. It is an error if the stack is empty.",
            "peek(): look at the top item without removing it.",
            "is_empty(): report whether there are no items.",
        ),
        example="Push 1, 2, 3 → the stack (bottom to top) is [1, 2, 3].\n"
                "pop() returns 3 → [1, 2].\n"
                "peek() returns 2 and leaves the stack unchanged.",
        pseudocode="push(x): append x to the end of the list\n"
                   "pop():   if empty: error\n"
                   "         remove and return the last item\n"
                   "peek():  if empty: error\n"
                   "         return the last item",
        applications=(
            "The function call stack that tracks which function to return to.",
            "Undo features in editors and the back button in browsers.",
            "Checking balanced brackets and evaluating expressions.",
        ),
        interview=(
            ("How would you check whether brackets like ([]{}) are balanced?",
             "Push each opening bracket. For each closing bracket, pop and check that it "
             "matches. The text is balanced if no mismatch occurs and the stack ends empty."),
            ("Can you build a queue from two stacks?",
             "Yes. Push into an 'in' stack; when dequeuing, if the 'out' stack is empty, pour "
             "everything from 'in' into it, which reverses the order. Each item moves at most "
             "twice, so operations are O(1) amortized."),
            ("What causes a 'stack overflow'?",
             "Too many nested function calls (usually runaway recursion) exhaust the memory "
             "reserved for the call stack."),
        ),
        source="data_structures/stack.py",
    ),
    Topic(
        name="Queue", category=STRUCTURES,
        definition="A queue is a collection where the first item added is the first one removed "
                   "(FIFO: First In, First Out), like people waiting in line.",
        steps=(
            "enqueue(x): add x to the back.",
            "dequeue(): remove and return the front item. It is an error if the queue is empty.",
            "peek(): look at the front item without removing it.",
            "is_empty(): report whether there are no items.",
        ),
        example="Enqueue A, B, C → front to back: [A, B, C].\n"
                "dequeue() returns A → [B, C].\n"
                "peek() returns B and leaves the queue unchanged.",
        pseudocode="enqueue(x): create a node for x\n"
                   "            link it after the tail; it becomes the new tail\n"
                   "dequeue():   if empty: error\n"
                   "            take the head node's value; head = head.next\n"
                   "            if the queue is now empty: tail = nothing",
        applications=(
            "Task scheduling, such as a print queue or job queue.",
            "Breadth-first search, which visits nodes level by level.",
            "Buffers between a fast producer and a slower consumer (streaming, networking).",
        ),
        interview=(
            ("Why does this project use a linked list instead of a Python list?",
             "list.pop(0) is O(n) because every item shifts forward. A linked list with head "
             "and tail pointers makes both enqueue and dequeue O(1)."),
            ("What is a circular queue?",
             "A fixed-size array where the front and back indexes wrap around, reusing freed "
             "space without shifting items."),
            ("Which algorithm uses a queue?",
             "Breadth-first search: neighbours are processed in the order they were discovered."),
        ),
        source="data_structures/queue.py",
    ),
    Topic(
        name="Singly Linked List", category=STRUCTURES,
        definition="A singly linked list is a chain of nodes. Each node stores a value and a "
                   "pointer to the next node, and the last node points to None.",
        steps=(
            "The list keeps a pointer called head to the first node.",
            "Insert at the beginning: create a node that points to the old head, then make it the "
            "new head.",
            "Insert at the end or at a position: walk to the previous node, then re-link "
            "the pointers.",
            "Delete by value: find the node before it and make that node skip over the target.",
            "Search or traverse: follow the next pointers from head until None.",
        ),
        example="Insert 1, 2, 3 at the end, then 0 at the beginning → 0 → 1 → 2 → 3 → None.\n"
                "Insert 9 at position 2 → 0 → 1 → 9 → 2 → 3 → None.\n"
                "Delete the value 1 → 0 → 9 → 2 → 3 → None.",
        pseudocode="insert_at_beginning(x): head = new Node(x, next = head)\n"
                   "insert_at_end(x):\n"
                   "    walk to the last node; last.next = new Node(x)\n"
                   "delete_by_value(x):\n"
                   "    if head.value == x: head = head.next\n"
                   "    else: find node p whose next.value == x\n"
                   "          p.next = p.next.next",
        applications=(
            "Building blocks for stacks, queues and hash table chains.",
            "Playlists or histories where items are inserted and removed in the middle.",
            "Memory allocators and other systems where items must be added without resizing "
            "an array.",
        ),
        interview=(
            ("Array versus linked list?",
             "Arrays give O(1) access by index but costly insertion in the middle. Linked "
             "lists give O(1) insertion once you hold the position, but O(n) access by index."),
            ("How do you reverse a singly linked list?",
             "Walk the list keeping previous, current and next pointers, pointing each node's "
             "next at the previous node. O(n) time, O(1) space."),
            ("How do you detect a cycle?",
             "Floyd's algorithm: move a slow pointer one step and a fast pointer two steps. If "
             "they ever meet, there is a cycle."),
            ("Why is insert at the end O(n) here?",
             "This list keeps only a head pointer, so it must walk to the last node. A tail "
             "pointer would make it O(1)."),
        ),
        source="data_structures/linked_list.py",
    ),
    Topic(
        name="Binary Search Tree", category=STRUCTURES,
        definition="A binary search tree (BST) stores keys in nodes with at most two children. "
                   "Every key in a node's left subtree is smaller than the node, and every key "
                   "in its right subtree is larger.",
        steps=(
            "Search or insert: start at the root; go left if the key is smaller, right if it is "
            "larger, until you find it or reach an empty spot.",
            "Delete a leaf: just remove it.",
            "Delete a node with one child: replace the node with its child.",
            "Delete a node with two children: copy the smallest key of its right subtree (the "
            "inorder successor) into the node, then delete that successor.",
            "Traversals: inorder (left, node, right) gives sorted order; preorder visits the "
            "node first; postorder visits it last.",
        ),
        example="Insert 5, 3, 8, 1, 4 → 5 is the root, 3 and 8 are its children, and 1 and 4 "
                "are the children of 3.\n"
                "Inorder: 1, 3, 4, 5, 8 (sorted).\n"
                "Preorder: 5, 3, 1, 4, 8.\n"
                "Postorder: 1, 4, 3, 8, 5.",
        pseudocode="search(key):\n"
                   "    node = root\n"
                   "    while node exists:\n"
                   "        if key == node.key: return found\n"
                   "        node = node.left if key < node.key else node.right\n"
                   "    return not found\n"
                   "\n"
                   "inorder(node): inorder(node.left); visit(node); inorder(node.right)",
        applications=(
            "Ordered sets and maps; C++ std::map and Java TreeMap use self-balancing BSTs.",
            "Range queries such as 'all keys between 10 and 20'.",
            "The idea behind database indexes (which use the related B-tree).",
        ),
        interview=(
            ("Why does an inorder traversal give sorted output?",
             "It visits everything smaller (left subtree), then the node, then everything "
             "larger (right subtree), at every level."),
            ("What is the worst case and how is it fixed?",
             "Inserting keys in sorted order makes a chain with height n, so operations "
             "are O(n). Self-balancing trees such as AVL or red-black trees keep the height at "
             "O(log n)."),
            ("How do you delete a node with two children?",
             "Replace its key with the inorder successor's key (or the predecessor's), then "
             "remove the successor, which has at most one child."),
            ("How can you validate that a tree is a BST?",
             "Check that an inorder traversal is strictly increasing, or pass down the allowed "
             "minimum and maximum for each subtree."),
        ),
        source="data_structures/binary_search_tree.py",
    ),
    Topic(
        name="Hash Table", category=STRUCTURES,
        definition="A hash table stores key-value pairs. A hash function turns each key into a "
                   "bucket number, so a value can usually be found without searching.",
        steps=(
            "Compute the key's hash code, then take it modulo the number of buckets to get the "
            "bucket index.",
            "Insert: add the (key, value) pair to that bucket, or update it if the key exists.",
            "Search: go to the key's bucket and look through its few pairs.",
            "Collision: two keys in the same bucket are kept together in a list. This is "
            "called separate chaining.",
            "If the table becomes too full (high load factor), grow it and re-hash every key.",
        ),
        example="A table with 4 buckets. Key 1 goes to bucket 1 (1 mod 4).\n"
                "Key 5 also goes to bucket 1 (5 mod 4), a collision, so bucket 1 holds the chain "
                "(1, …) → (5, …).\n"
                "Key 2 goes to bucket 2.\n"
                "Searching for key 5 goes to bucket 1 and walks the short chain.",
        pseudocode="index = hash(key) mod number_of_buckets\n"
                   "put(key, value):\n"
                   "    for each pair in bucket[index]:\n"
                   "        if pair.key == key: update value; return\n"
                   "    append (key, value) to bucket[index]\n"
                   "get(key):\n"
                   "    for each pair in bucket[index]:\n"
                   "        if pair.key == key: return pair.value\n"
                   "    error: key not found",
        applications=(
            "Dictionaries and sets in most languages (Python dict and set).",
            "Caches and counting how often each word appears.",
            "Removing duplicates and quickly checking membership.",
        ),
        interview=(
            ("What is a collision and how can it be handled?",
             "Two keys map to the same bucket. Separate chaining keeps a list per bucket; "
             "open addressing instead probes for another free slot in the array."),
            ("Why is lookup O(1) on average but O(n) in the worst case?",
             "With a good hash function and a low load factor, buckets stay short. If many keys "
             "land in one bucket, lookup degenerates into scanning that long chain."),
            ("What is the load factor and why resize?",
             "Items divided by buckets. Keeping it low (for example below 0.75) keeps chains "
             "short; growing the table and re-hashing restores that."),
            ("Why must dictionary keys be immutable?",
             "A key's hash must not change while it is stored, or the item would be in the wrong "
             "bucket and could not be found."),
        ),
        source="data_structures/hash_table.py",
    ),
]

TOPICS: dict[str, Topic] = {topic.name: topic for topic in _TOPICS}

CATEGORIES: dict[str, list[str]] = {
    category: [topic.name for topic in _TOPICS if topic.category == category]
    for category in (SORTING, SEARCHING, STRUCTURES)
}
