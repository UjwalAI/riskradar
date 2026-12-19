import sys, time, json
N = sys.argv[1]
from pyspark.sql import SparkSession, functions as F, Window

spark = (SparkSession.builder.master(f"local[{N}]").appName(f"scale_{N}")
         .config("spark.driver.memory", "4g")
         .config("spark.sql.shuffle.partitions", "32")
         .config("spark.ui.showConsoleProgress", "false")
         .getOrCreate())
spark.sparkContext.setLogLevel("ERROR")

def job():
    zh = spark.read.parquet("data/zip_hour.parquet")
    w = Window.partitionBy("zip_code").orderBy("hour_key")
    return (zh
        .withColumn("h24",  F.sum("n_crashes").over(w.rowsBetween(-24, -1)))
        .withColumn("h168", F.sum("n_crashes").over(w.rowsBetween(-168, -1)))
        .withColumn("p24",  F.sum("precipitation").over(w.rowsBetween(-24, -1)))
        .groupBy("borough", F.substring("hour_key", 1, 7).alias("month"))
        .agg(F.sum("h24").alias("a"), F.sum("h168").alias("b"),
             F.sum("p24").alias("c"), F.count("*").alias("n"))
        .agg(F.sum("a"), F.sum("b"), F.sum("c"), F.sum("n")).first())

job()                                   # warm-up run (not timed)
times = []
for _ in range(2):                      # two timed runs, averaged
    t0 = time.time(); r = job(); times.append(time.time() - t0)

print(json.dumps({"cores": int(N), "seconds": sum(times) / len(times), "rows": int(r[3])}))
spark.stop()
