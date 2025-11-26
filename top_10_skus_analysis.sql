-- Top 10 Most-Selling SKUs by Quantity
SELECT SKU, SUM(QuantitySold) AS TotalQuantity
FROM SalesData
GROUP BY SKU
ORDER BY TotalQuantity DESC
LIMIT 10;

-- Top 10 Most-Selling SKUs by Value
SELECT SKU, SUM(ValueSold) AS TotalValue
FROM SalesData
GROUP BY SKU
ORDER BY TotalValue DESC
LIMIT 10;

-- Top 10 Least-Selling SKUs by Quantity
SELECT SKU, SUM(QuantitySold) AS TotalQuantity
FROM SalesData
GROUP BY SKU
ORDER BY TotalQuantity ASC
LIMIT 10;

-- Top 10 Least-Selling SKUs by Value
SELECT SKU, SUM(ValueSold) AS TotalValue
FROM SalesData
GROUP BY SKU
ORDER BY TotalValue ASC
LIMIT 10;