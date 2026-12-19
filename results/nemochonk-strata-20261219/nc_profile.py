# run a wide mix of prompts so that the engine's use counts (NCX_PEER_HEAT) cover real work: nc_profile.py <port> [max_tokens]
import json,sys,urllib.request
U=f'http://127.0.0.1:{sys.argv[1]}/v1/chat/completions'; mx=int(sys.argv[2]) if len(sys.argv)>2 else 350
P=["Write a C++ class for a thread-safe LRU cache with get and put, and explain the locking.",
   "Write a JavaScript function that debounces another function, with a usage example in a web page.",
   "Write a SQL query that finds the top 3 customers by revenue per month, and explain each clause.",
   "Explain how a transformer language model works to a high-school student.",
   "Solve step by step: a train leaves at 9:15 at 80 km/h, another at 10:00 at 110 km/h on the same track. When does the second catch the first?",
   "Translate to Arabic and then to French: 'The meeting is moved to Thursday afternoon because the report is not ready.'",
   "Write a short business email declining a supplier's offer politely, then a casual version of the same message.",
   "Give a JSON object describing a library book with nested author and loan history fields, then describe the schema.",
   "Write a bash script that backs up a folder with a date in the name and deletes backups older than 14 days.",
   "Compare electric and petrol cars in a table with five rows, then write a recommendation.",
   "Write a Rust function that reads a CSV file and sums one column, with error handling.",
   "List the steps to debug a web server that returns 502 errors, with the commands you would run.",
   "Write a poem of eight lines about the sea at night, then explain two of its images.",
   "Prove that the sum of two even numbers is even, then give a counterexample to 'the sum of two primes is prime'.",
   "Write unit tests in Python (pytest) for a function that validates email addresses.",
   "Summarize the causes and effects of the industrial revolution in ten bullet points."]
n=0
for c in P:
    b={"messages":[{"role":"user","content":c}],"max_tokens":mx,"temperature":0}
    r=json.load(urllib.request.urlopen(urllib.request.Request(U,json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=1800))
    n+=r['usage']['completion_tokens']
print('tokens generated',n)
