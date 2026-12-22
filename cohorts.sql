CREATE VIEW days AS
SELECT id, day, SUM(units) AS units, SUM(cents) AS cents,
       MIN(day) OVER(PARTITION BY id) AS acquired
FROM sales GROUP BY id,day;

CREATE VIEW customers AS
WITH aged AS (
 SELECT *, CAST(julianday(day)-julianday(acquired) AS INTEGER) AS age FROM days
)
SELECT id, substr(acquired,1,7) AS Cohort,
 CASE SUM(CASE WHEN age=0 THEN units END)
 WHEN 1 THEN '1 CD' WHEN 2 THEN '2 CDs' ELSE '3+ CDs' END AS Basket,
 MAX(age BETWEEN 1 AND 30) AS Repeat30,
 MAX(age BETWEEN 1 AND 90) AS Repeat90,
 SUM(CASE WHEN age <= 90 THEN cents ELSE 0 END) AS Revenue90,
 SUM(CASE WHEN age BETWEEN 1 AND 90 THEN cents ELSE 0 END) AS ReturnRevenue90
FROM aged GROUP BY id,acquired;

SELECT Cohort,Basket,COUNT(*) AS Acquired,SUM(Repeat30) AS Buyers30,
 SUM(Repeat90) AS Buyers90,SUM(Revenue90) AS Cents90,
 SUM(ReturnRevenue90) AS RepeatCents90
FROM customers GROUP BY Cohort,Basket ORDER BY Cohort,Basket;
