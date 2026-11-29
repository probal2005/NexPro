<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Stock API

A NexPro form and JSON API backed by a SQLite file. The program validates stock
with a typed record and binds user values as SQL parameters.

## Run locally

From the repository root, create a data folder and start the server.

sh
mkdir stock-data
nexpro run --io-root stock-data --allow-network examples/stock-api/main.pa


Open **http://127.0.0.1:8000/** to enter a SKU and quantity. Stop the program
with Ctrl+C. Restart it with the same data folder to read saved stock.

| Method and path | Result |
| --- | --- |
| GET / | Editable HTML form |
| POST /stock | Validate and save the submitted form |
| GET /api/stock | All stock records as JSON |
| GET /api/stock/{sku} | One stock record or JSON 404 |
| POST /api/stock | Validate and save a JSON record |

In a shell with curl:

sh
curl -X POST http://127.0.0.1:8000/api/stock -H 'Content-Type: application/json' -d '{"sku":"RICE","quantity":3}'
curl http://127.0.0.1:8000/api/stock/RICE


Both requests return a record with SKU `RICE` and quantity `3`. A negative
quantity returns status 400 and preserves the saved record.

## Use standalone Python

sh
nexpro compile examples/stock-api/main.pa -o stock.py
python stock.py --io-root stock-data --allow-network


The listener is a local development server on IPv4 loopback. See the
[host runtime reference](../../docs/host-runtime.md) for its scope.
