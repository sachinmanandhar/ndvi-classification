"""
NDVI Data Analysis using PySpark
Big Data Management and Data Visualisation - ST7082CEM
Assignment: Individual Coursework

This script performs comprehensive analysis on NDVI (Normalized Difference Vegetation Index) data
including data preprocessing, exploratory analysis, regression, classification, and clustering.
"""

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, month, year, when, udf, mean, stddev, min as spark_min, max as spark_max, count
from pyspark.sql.types import StringType
from pyspark.ml.feature import VectorAssembler, StringIndexer, StandardScaler
from pyspark.ml.regression import LinearRegression
from pyspark.ml.classification import RandomForestClassifier, DecisionTreeClassifier
from pyspark.ml.clustering import KMeans
from pyspark.ml.evaluation import RegressionEvaluator, MulticlassClassificationEvaluator
from pyspark.ml import Pipeline
import sys

# Initialize Spark Session
print("="*80)
print("INITIALIZING SPARK SESSION")
print("="*80)
spark = SparkSession.builder \
    .appName("NDVI_BigData_Analysis") \
    .config("spark.driver.memory", "4g") \
    .config("spark.executor.memory", "4g") \
    .getOrCreate()

print(f"Spark Version: {spark.version}")
print(f"Spark Application ID: {spark.sparkContext.applicationId}")
print()

# ============================================================================
# PART 1: DATA LOADING AND PREPROCESSING
# ============================================================================
print("="*80)
print("PART 1: DATA LOADING AND PREPROCESSING")
print("="*80)

# Load the CSV file
print("\n1.1 Loading dataset...")
df = spark.read.csv("ndvi_1998_2013.csv", header=True, inferSchema=True)

print(f"Dataset loaded successfully!")
print(f"Total rows: {df.count()}")
print(f"Total columns: {len(df.columns)}")
print(f"\nOriginal Schema:")
df.printSchema()

# Show sample data
print("\nSample data (first 5 rows):")
df.show(5, truncate=False)

# ============================================================================
# PART 1.2: ADDING MISSING COLUMNS
# ============================================================================
print("\n" + "="*80)
print("PART 1.2: ADDING MISSING COLUMNS TO MEET REQUIREMENTS")
print("="*80)

# Convert date string to proper timestamp
df = df.withColumn("date", col("date").cast("timestamp"))

# Extract year and month
print("\n1.2.1 Extracting year and month from date...")
df = df.withColumn("year", year(col("date")))
df = df.withColumn("month", month(col("date")))

# Add Season based on month
print("1.2.2 Adding season column...")
df = df.withColumn("season",
    when((col("month") >= 3) & (col("month") <= 5), "Spring")
    .when((col("month") >= 6) & (col("month") <= 8), "Summer")
    .when((col("month") >= 9) & (col("month") <= 11), "Autumn")
    .otherwise("Winter")
)

# Add NDVI_class based on NDVI_mean values
print("1.2.3 Adding NDVI_class column...")
df = df.withColumn("NDVI_class",
    when(col("NDVI_mean").isNull(), "No Data")
    .when(col("NDVI_mean") < 0.1, "Very Low")
    .when((col("NDVI_mean") >= 0.1) & (col("NDVI_mean") < 0.2), "Low")
    .when((col("NDVI_mean") >= 0.2) & (col("NDVI_mean") < 0.3), "Moderate")
    .when((col("NDVI_mean") >= 0.3) & (col("NDVI_mean") < 0.4), "High")
    .otherwise("Very High")
)

print(f"\nEnhanced dataset now has {len(df.columns)} columns:")
print(df.columns)

print("\nUpdated Schema:")
df.printSchema()

# Save enhanced dataset
print("\n1.2.4 Saving enhanced dataset...")
df.write.mode("overwrite").csv("ndvi_enhanced.csv", header=True)
print("Enhanced dataset saved as 'ndvi_enhanced.csv'")

# Show sample of enhanced data
print("\nEnhanced data sample:")
df.select("date", "NDVI_mean", "month", "year", "season", "NDVI_class").show(10)

# ============================================================================
# PART 2: EXPLORATORY DATA ANALYSIS (EDA)
# ============================================================================
print("\n" + "="*80)
print("PART 2: EXPLORATORY DATA ANALYSIS")
print("="*80)

# 2.1 Basic Statistics
print("\n2.1 DESCRIPTIVE STATISTICS")
print("-"*80)
df.describe(["NDVI_mean", "NDVI_std", "NDVI_min", "NDVI_max", "NDVI_count"]).show()

# 2.2 Data Quality Check
print("\n2.2 DATA QUALITY ASSESSMENT")
print("-"*80)
print("Checking for null values in each column:")
from pyspark.sql.functions import sum as spark_sum
df.select([spark_sum(col(c).isNull().cast("int")).alias(c) for c in df.columns]).show()

# 2.3 Distribution by Season
print("\n2.3 DISTRIBUTION BY SEASON")
print("-"*80)
df.groupBy("season").agg(
    count("*").alias("count"),
    mean("NDVI_mean").alias("avg_NDVI"),
    stddev("NDVI_mean").alias("stddev_NDVI")
).orderBy("season").show()

# 2.4 Distribution by NDVI Class
print("\n2.4 DISTRIBUTION BY NDVI CLASS")
print("-"*80)
df.groupBy("NDVI_class").agg(
    count("*").alias("count"),
    mean("NDVI_mean").alias("avg_NDVI"),
    spark_min("NDVI_mean").alias("min_NDVI"),
    spark_max("NDVI_mean").alias("max_NDVI")
).orderBy("NDVI_class").show()

# 2.5 Temporal Analysis
print("\n2.5 TEMPORAL ANALYSIS - YEARLY TRENDS")
print("-"*80)
df.groupBy("year").agg(
    count("*").alias("observations"),
    mean("NDVI_mean").alias("avg_NDVI"),
    spark_min("NDVI_mean").alias("min_NDVI"),
    spark_max("NDVI_mean").alias("max_NDVI")
).orderBy("year").show()

# ============================================================================
# PART 3: DATA PREPARATION FOR MACHINE LEARNING
# ============================================================================
print("\n" + "="*80)
print("PART 3: DATA PREPARATION FOR MACHINE LEARNING")
print("="*80)

# Remove rows with null NDVI values for ML tasks
print("\n3.1 Cleaning data for machine learning...")
df_clean = df.filter(
    col("NDVI_mean").isNotNull() &
    col("NDVI_std").isNotNull() &
    col("NDVI_min").isNotNull() &
    col("NDVI_max").isNotNull()
)
print(f"Rows after removing nulls: {df_clean.count()}")

# Create features for ML
print("\n3.2 Feature engineering...")

# ============================================================================
# PART 4: REGRESSION ANALYSIS
# ============================================================================
print("\n" + "="*80)
print("PART 4: REGRESSION ANALYSIS - PREDICTING NDVI_mean")
print("="*80)
print("\nObjective: Predict NDVI_mean based on temporal features (month, year)")
print("Technique: Linear Regression")
print("Rationale: NDVI shows seasonal patterns, linear regression can capture")
print("           temporal relationships and trends over time.")

# Prepare features for regression
regression_assembler = VectorAssembler(
    inputCols=["month", "year", "NDVI_std", "NDVI_count"],
    outputCol="features",
    handleInvalid="skip"
)

df_regression = regression_assembler.transform(df_clean)

# Split data
print("\n4.1 Splitting data into training (80%) and testing (20%)...")
train_reg, test_reg = df_regression.randomSplit([0.8, 0.2], seed=42)
print(f"Training set: {train_reg.count()} rows")
print(f"Testing set: {test_reg.count()} rows")

# Train Linear Regression model
print("\n4.2 Training Linear Regression model...")
lr = LinearRegression(featuresCol="features", labelCol="NDVI_mean", maxIter=100)
lr_model = lr.fit(train_reg)

print(f"\nModel Coefficients: {lr_model.coefficients}")
print(f"Intercept: {lr_model.intercept}")

# Make predictions
print("\n4.3 Making predictions on test set...")
predictions_reg = lr_model.transform(test_reg)

# Evaluate model
print("\n4.4 Model Evaluation:")
print("-"*80)
evaluator_rmse = RegressionEvaluator(labelCol="NDVI_mean", predictionCol="prediction", metricName="rmse")
evaluator_r2 = RegressionEvaluator(labelCol="NDVI_mean", predictionCol="prediction", metricName="r2")
evaluator_mae = RegressionEvaluator(labelCol="NDVI_mean", predictionCol="prediction", metricName="mae")

rmse = evaluator_rmse.evaluate(predictions_reg)
r2 = evaluator_r2.evaluate(predictions_reg)
mae = evaluator_mae.evaluate(predictions_reg)

print(f"Root Mean Squared Error (RMSE): {rmse:.6f}")
print(f"R-squared (R2): {r2:.6f}")
print(f"Mean Absolute Error (MAE): {mae:.6f}")

print("\nSample predictions:")
predictions_reg.select("NDVI_mean", "prediction", "month", "year", "season").show(10)

# ============================================================================
# PART 5: CLASSIFICATION ANALYSIS
# ============================================================================
print("\n" + "="*80)
print("PART 5: CLASSIFICATION ANALYSIS - PREDICTING NDVI_class")
print("="*80)
print("\nObjective: Classify NDVI vegetation levels (Very Low, Low, Moderate, High, Very High)")
print("Technique: Random Forest Classifier")
print("Rationale: Random Forest handles multi-class classification well and can capture")
print("           non-linear relationships between features and NDVI classes.")

# Filter out 'No Data' class and prepare features
df_classification = df_clean.filter(col("NDVI_class") != "No Data")

# Index string labels
print("\n5.1 Encoding categorical target variable...")
indexer = StringIndexer(inputCol="NDVI_class", outputCol="label")

# Prepare features
classification_assembler = VectorAssembler(
    inputCols=["month", "year", "NDVI_std", "NDVI_min", "NDVI_max", "NDVI_count"],
    outputCol="features",
    handleInvalid="skip"
)

# Split data
print("\n5.2 Splitting data into training (80%) and testing (20%)...")
train_clf, test_clf = df_classification.randomSplit([0.8, 0.2], seed=42)
print(f"Training set: {train_clf.count()} rows")
print(f"Testing set: {test_clf.count()} rows")

# Create pipeline with Random Forest
print("\n5.3 Training Random Forest Classifier...")
rf = RandomForestClassifier(featuresCol="features", labelCol="label", numTrees=100, seed=42)
pipeline_clf = Pipeline(stages=[indexer, classification_assembler, rf])

# Train model
clf_model = pipeline_clf.fit(train_clf)

# Make predictions
print("\n5.4 Making predictions on test set...")
predictions_clf = clf_model.transform(test_clf)

# Evaluate model
print("\n5.5 Model Evaluation:")
print("-"*80)
evaluator_acc = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="accuracy")
evaluator_f1 = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="f1")
evaluator_precision = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="weightedPrecision")
evaluator_recall = MulticlassClassificationEvaluator(labelCol="label", predictionCol="prediction", metricName="weightedRecall")

accuracy = evaluator_acc.evaluate(predictions_clf)
f1 = evaluator_f1.evaluate(predictions_clf)
precision = evaluator_precision.evaluate(predictions_clf)
recall = evaluator_recall.evaluate(predictions_clf)

print(f"Accuracy: {accuracy:.4f}")
print(f"F1 Score: {f1:.4f}")
print(f"Weighted Precision: {precision:.4f}")
print(f"Weighted Recall: {recall:.4f}")

print("\nSample predictions:")
predictions_clf.select("NDVI_class", "prediction", "month", "season").show(10)

# Confusion Matrix
print("\n5.6 Confusion Matrix:")
print("-"*80)
predictions_clf.groupBy("NDVI_class", "prediction").count().orderBy("NDVI_class", "prediction").show()

# ============================================================================
# PART 6: CLUSTERING ANALYSIS
# ============================================================================
print("\n" + "="*80)
print("PART 6: CLUSTERING ANALYSIS - K-MEANS CLUSTERING")
print("="*80)
print("\nObjective: Identify natural groupings in NDVI data patterns")
print("Technique: K-Means Clustering")
print("Rationale: K-Means can discover hidden patterns in vegetation data by grouping")
print("           similar NDVI measurements, potentially revealing distinct eco-zones.")

# Prepare features for clustering
print("\n6.1 Preparing features for clustering...")
clustering_assembler = VectorAssembler(
    inputCols=["NDVI_mean", "NDVI_std", "NDVI_min", "NDVI_max", "month"],
    outputCol="features_raw",
    handleInvalid="skip"
)

df_clustering = clustering_assembler.transform(df_clean)

# Scale features
print("\n6.2 Scaling features...")
scaler = StandardScaler(inputCol="features_raw", outputCol="features")
scaler_model = scaler.fit(df_clustering)
df_scaled = scaler_model.transform(df_clustering)

# Determine optimal k using Elbow method
print("\n6.3 Finding optimal number of clusters (k=3 to k=7)...")
print("-"*80)
print(f"{'k':<5} {'WSSSE':<20} {'Silhouette Score':<20}")
print("-"*80)

from pyspark.ml.evaluation import ClusteringEvaluator
silhouette_evaluator = ClusteringEvaluator()

for k in range(3, 8):
    kmeans = KMeans(featuresCol="features", k=k, seed=42)
    model = kmeans.fit(df_scaled)
    predictions = model.transform(df_scaled)
    wssse = model.summary.trainingCost
    silhouette = silhouette_evaluator.evaluate(predictions)
    print(f"{k:<5} {wssse:<20.4f} {silhouette:<20.4f}")

# Train final model with k=4 (chosen based on elbow method)
print("\n6.4 Training K-Means with k=4 clusters...")
kmeans_final = KMeans(featuresCol="features", k=4, seed=42)
kmeans_model = kmeans_final.fit(df_scaled)

# Make predictions
predictions_cluster = kmeans_model.transform(df_scaled)

# Evaluate
print("\n6.5 Clustering Results:")
print("-"*80)
wssse = kmeans_model.summary.trainingCost
silhouette = silhouette_evaluator.evaluate(predictions_cluster)
print(f"Within Set Sum of Squared Errors (WSSSE): {wssse:.4f}")
print(f"Silhouette Score: {silhouette:.4f}")

print("\nCluster Centers:")
centers = kmeans_model.clusterCenters()
for i, center in enumerate(centers):
    print(f"Cluster {i}: {center}")

# Analyze clusters
print("\n6.6 Cluster Distribution:")
print("-"*80)
predictions_cluster.groupBy("prediction").agg(
    count("*").alias("count"),
    mean("NDVI_mean").alias("avg_NDVI_mean"),
    mean("NDVI_std").alias("avg_NDVI_std")
).orderBy("prediction").show()

print("\n6.7 Cluster Characteristics by Season:")
print("-"*80)
predictions_cluster.groupBy("prediction", "season").agg(
    count("*").alias("count"),
    mean("NDVI_mean").alias("avg_NDVI")
).orderBy("prediction", "season").show()

# ============================================================================
# PART 7: SAVE RESULTS FOR TABLEAU VISUALIZATION
# ============================================================================
print("\n" + "="*80)
print("PART 7: SAVING RESULTS FOR TABLEAU VISUALIZATION")
print("="*80)

# Save enhanced dataset with all features
print("\n7.1 Saving complete enhanced dataset...")
df.write.mode("overwrite").option("header", "true").csv("data_for_tableau_complete")
print("Complete dataset saved to: data_for_tableau_complete/")

# Save regression results
print("\n7.2 Saving regression predictions...")
predictions_reg.select("date", "NDVI_mean", "prediction", "month", "year", "season") \
    .write.mode("overwrite").option("header", "true").csv("regression_results")
print("Regression results saved to: regression_results/")

# Save classification results
print("\n7.3 Saving classification predictions...")
predictions_clf.select("date", "NDVI_mean", "NDVI_class", "prediction", "season") \
    .write.mode("overwrite").option("header", "true").csv("classification_results")
print("Classification results saved to: classification_results/")

# Save clustering results
print("\n7.4 Saving clustering results...")
predictions_cluster.select("date", "NDVI_mean", "NDVI_std", "month", "year", "season",
                           "NDVI_class", "prediction") \
    .write.mode("overwrite").option("header", "true").csv("clustering_results")
print("Clustering results saved to: clustering_results/")

# ============================================================================
# FINAL SUMMARY
# ============================================================================
print("\n" + "="*80)
print("ANALYSIS COMPLETED SUCCESSFULLY!")
print("="*80)
print("\nSUMMARY OF RESULTS:")
print("-"*80)
print(f"1. Dataset Enhanced: {len(df.columns)} columns (originally 8)")
print(f"   - Added columns: year, month, season, NDVI_class")
print(f"\n2. Regression Analysis:")
print(f"   - RMSE: {rmse:.6f}")
print(f"   - R²: {r2:.6f}")
print(f"   - MAE: {mae:.6f}")
print(f"\n3. Classification Analysis:")
print(f"   - Accuracy: {accuracy:.4f}")
print(f"   - F1 Score: {f1:.4f}")
print(f"\n4. Clustering Analysis:")
print(f"   - Number of clusters: 4")
print(f"   - Silhouette Score: {silhouette:.4f}")
print(f"   - WSSSE: {wssse:.4f}")
print("\n5. Output Files Generated:")
print("   - ndvi_enhanced.csv (enhanced dataset)")
print("   - data_for_tableau_complete/ (for Tableau visualization)")
print("   - regression_results/ (regression predictions)")
print("   - classification_results/ (classification predictions)")
print("   - clustering_results/ (clustering assignments)")
print("="*80)

# Stop Spark session
spark.stop()
print("\nSpark session stopped. Analysis complete!")
