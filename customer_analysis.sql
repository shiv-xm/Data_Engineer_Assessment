-- Top 10 Customers by Total Value Purchased
SELECT CustomerID, SUM(ValueSold) AS TotalValue
FROM SalesData
GROUP BY CustomerID
ORDER BY TotalValue DESC
LIMIT 10;