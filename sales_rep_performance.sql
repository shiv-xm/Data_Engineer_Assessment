-- Top 10 Sales Representatives by Value Sold
SELECT SalesRepID, SUM(ValueSold) AS TotalValue
FROM SalesData
GROUP BY SalesRepID
ORDER BY TotalValue DESC
LIMIT 10;

-- Top 10 Sales Representatives by Time Spent
SELECT SalesRepID, SUM(TimeSpent) AS TotalTime
FROM SalesData
GROUP BY SalesRepID
ORDER BY TotalTime DESC
LIMIT 10;

-- Day-Wise Average Value Sold for Top 10 Sales Representatives
SELECT SalesRepID, Date, AVG(ValueSold) AS AvgValueSold
FROM SalesData
WHERE SalesRepID IN (
    SELECT SalesRepID
    FROM SalesData
    GROUP BY SalesRepID
    ORDER BY SUM(ValueSold) DESC
    LIMIT 10
)
GROUP BY SalesRepID, Date;

-- Day-Wise Average Time Spent for Top 10 Sales Representatives
SELECT SalesRepID, Date, AVG(TimeSpent) AS AvgTimeSpent
FROM SalesData
WHERE SalesRepID IN (
    SELECT SalesRepID
    FROM SalesData
    GROUP BY SalesRepID
    ORDER BY SUM(ValueSold) DESC
    LIMIT 10
)
GROUP BY SalesRepID, Date;