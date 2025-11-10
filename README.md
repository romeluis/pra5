# PRA5
Deployed at: http://ece444-pra5-env.eba-3zm6znq2.us-east-2.elasticbeanstalk.com/demo

## Methodology
Testing of the application was done through the `benchmark.py` script which has 4 test cases (2 false, 2 true) and repeatedly sends the request 100 times and measures the latency.

## Results
![Result graph](performance_boxplot.png)
|Test Case|	Average Latency|	Median|	Min|	Max|	Std Dev|
|---|---|---|---|---|---|
|Fake News 1|	63.80 ms|	62.97 ms|	51.22 ms|	100.03 ms|	6.84 ms|
|Fake News 2|	59.59 ms|	59.38 ms|	50.90 ms|	70.64 ms|	4.09 ms|
|Real News 1|	61.08 ms|	60.74 ms|	51.50 ms|	76.01 ms|	5.20 ms|
|Real News 2|	61.95 ms|	61.98 ms|	53.15 ms|	70.75 ms|	4.58 ms|
