# AI305 Task 4: Model Deployment

A Flask app with two prediction routes, packaged in Docker.

| Route | Model | Output |
|---|---|---|
| `POST /predict/price` | Best regression model (SVR, Part 2) | Price in SAR |
| `POST /predict/gear_type` | Best classification model (Random Forest, Part 3) | Automatic / Manual + probabilities |
| `GET /health` | - | Checks the app is running |

## Files

```
app.py              Flask app
requirements.txt    Python libraries
Dockerfile          Builds the container image
test_api.py         Calls the endpoints
models/             price_model.joblib, gear_type_model.joblib (saved in Parts 2 and 3)
```

## Run

```bash
# 1. Build the image
docker build -t car-api .

# 2. Run it as a container
docker run -d -p 5000:5000 --name car-api car-api

# 3. Test the two endpoints
pip install requests
python test_api.py

# 4. Show the container's logs
docker logs car-api
```

Test with curl:

```bash
curl -X POST http://localhost:5000/predict/price -H "Content-Type: application/json" \
  -d '{"Year":2018,"Engine_Size":2.5,"Mileage":90000,"Make":"Toyota","Type":"Camry","Origin":"Saudi","Color":"White","Options":"Full","Fuel_Type":"Gas","Gear_Type":"Automatic","Region":"Riyadh"}'
```

## Inputs

- `/predict/price` needs: Year, Engine_Size, Mileage, Make, Type, Origin, Color, Options, Fuel_Type, Gear_Type, Region.
- `/predict/gear_type` needs the same fields **except Gear_Type**. Price is optional. A price of 0 or no price counts as "not listed", which is the same rule used in Part 3.

Stop and remove the container with `docker stop car-api && docker rm car-api`.
