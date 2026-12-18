# Cloud Lab 7 Submission — API Gateway and DynamoDB

- **Student name:** MENG LEANGEI
- **Student ID:** e20221618
- **Learner Lab user name:** voclabs/user5789707=MENG_LEANGEI_2
- **Date completed:** 2026-12-18

---

## 1. DynamoDB table

![Fruits table](images/01-dynamodb-table.png)

The `Fruits` table is **Active** in `us-east-1`. Its partition key is `Name` (String), its sort key is `Color` (String), and it uses on-demand capacity.

## 2. Table items

![Items in the Fruits table](images/02-dynamodb-items.png)

I ran `populate_table.py` to add three items. A scan returns all three: `Apple / Green / Sour`, `Apple / Red / Sweet` and `Lemon / Yellow / Sour`.

## 3. REST API resources

![API resources and methods](images/03-api-resources.png)

`FruitsAPI` (`6kfd655g96`) has the resource `/fruit` with a `POST` method, and the child resource `/fruit/{name}` with a `GET` method. Both methods use the **AWS** integration type with DynamoDB in `us-east-1`. The `OPTIONS` method on `/fruit` was added for CORS.

## 4. GET mapping template

![GET mapping template](images/04-get-mapping-template.png)

The `GET /fruit/{name}` integration request calls the DynamoDB `GetItem` action. Its `application/json` mapping template is:

```json
{
    "TableName": "Fruits",
    "Key": {
        "Name":  { "S": "$input.params('name')" },
        "Color": { "S": "$input.params('color')" }
    }
}
```

## 5. POST /fruit

![POST request](images/05-post-request.png)

`add_fruit.py` sends `POST /fruit` with `{"name": "Grapes", "color": "Green", "flavor": "Sour"}`. DynamoDB `PutItem` returns an empty object `{}` when it succeeds. The script then calls `GET /fruit/Grapes?color=Green`, and the response shows the new item.

## 6. GET /fruit/{name}

![GET request](images/06-get-request.png)

`get_fruit.py` calls `GET /fruit/Apple?color=Red` and receives the item `Apple / Red / Sweet` in DynamoDB JSON format.

## 7. Stage and Invoke URL

![Stage v1](images/07-stage.png)

The API is deployed to stage **`v1`**. Invoke URL: `https://6kfd655g96.execute-api.us-east-1.amazonaws.com/v1`

## Scripts

- [populate_table.py](populate_table.py): adds the three starting items with boto3 `put_item`.
- [get_fruit.py](get_fruit.py): calls `GET /fruit/{name}?color=...` for one fruit.
- [add_fruit.py](add_fruit.py): calls `POST /fruit` to add Grapes, then reads it back with `GET`.

---

## Questions

**1. `Apple / Red` and `Apple / Green` are two separate items. Why does DynamoDB accept two items with the same `Name`?**

The table has a **composite primary key**: partition key `Name` plus sort key `Color`. An item is identified by the pair of values, not by `Name` alone. `(Apple, Red)` and `(Apple, Green)` are different keys, so DynamoDB stores them as two items in the same partition (`Apple`), sorted by `Color`. Only when both `Name` and `Color` match an existing item does `PutItem` replace that item instead of adding a new one.

**2. Your API's `GET` method sends a `POST` request to DynamoDB. Explain why.**

The client's HTTP method and the integration's HTTP method are separate settings. The client uses `GET` because it is reading data. Behind the API, DynamoDB is not a REST API: every DynamoDB action (`GetItem`, `PutItem`, `Query`…) is called with an HTTP **POST** to one endpoint. The action name goes in the request, and the parameters go in a JSON body. A `GET` request cannot carry that body, so the integration must use `POST` even when the operation only reads data.

**3. What does a mapping template do? Use your GET template as the example: where does each value come from?**

A mapping template is a Velocity (VTL) template that API Gateway runs on the incoming request. It turns the client's request into the exact JSON body the backend expects. In my GET template:

- `"TableName": "Fruits"` is fixed text written in the template.
- `$input.params('name')` comes from the **path parameter** `{name}` in `/fruit/{name}`, for example `Apple`.
- `$input.params('color')` comes from the **query string parameter** `?color=Red`.
- The `"S"` type markers are also fixed text. They tell DynamoDB the values are strings.

So `GET /fruit/Apple?color=Red` becomes `{"TableName":"Fruits","Key":{"Name":{"S":"Apple"},"Color":{"S":"Red"}}}`, which is sent to `GetItem`.

**4. What happened when you called `GET /fruit/Apple` without the `color` parameter? Why?**

The item was not returned. Instead, the response held a DynamoDB `ValidationException` error message. Without `?color=...`, `$input.params('color')` gives an empty string, so the template sends `"Color": {"S": ""}`. `GetItem` needs the **complete** primary key, both partition key and sort key, and a key attribute cannot be an empty string. DynamoDB therefore rejects the request. To get every Apple without a color, I would need a `Query` on `Name = Apple` instead of `GetItem`.

**5. This API has no server and no Lambda function. Name one advantage and one limit of integrating API Gateway directly with DynamoDB.**

- **Advantage:** There is less to build, pay for and run. No Lambda code to write or maintain, no cold starts, lower latency, and no Lambda bill. API Gateway calls DynamoDB directly, and both scale automatically.
- **Limit:** All logic must fit into VTL mapping templates. These are hard to write, test and debug, and cannot do complex validation, business rules, or calls to other services. The API also exposes DynamoDB's raw format (for example `{"S": "Red"}` and raw error messages) unless more templates are written to reshape the responses.

## Clean up

- [ ] `FruitsAPI` deleted.
- [ ] `Fruits` table deleted.
