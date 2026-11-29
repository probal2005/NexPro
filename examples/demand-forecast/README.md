<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Demand Forecast

This NexPro example builds a pandas dataframe, converts its training features
into a NumPy array, fits an ordinary least-squares summary and a scikit-learn
model, then writes a Matplotlib chart. Its training and holdout weeks are fixed
so the program can demonstrate the workflow with a reproducible sample.

```sh
python -m pip install '.[science,ml]'
mkdir forecast-output
nexpro run --allow-python --io-root forecast-output examples/demand-forecast/main.pa
```

The sample reports a weekly trend of 2 units, zero mean absolute error on
the two holdout weeks, and forecasts of 22 and 24 units. It saves
`forecast-output/demand.png`. The dataset follows an exact line for teaching.

To generate and run standalone Python in the same Python environment:

```sh
nexpro compile examples/demand-forecast/main.pa -o forecast.py
python forecast.py --allow-python --io-root forecast-output
```

See the [adapter reference](../../docs/python-interop.md) for dependency
options, supported types, and execution limits.
