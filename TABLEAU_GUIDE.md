# Quick Tableau Guide for NDVI Analysis

## Getting Started

### Step 1: Import Data
1. Open Tableau Desktop (or Tableau Public)
2. Click "Connect" → "Text file"
3. Navigate to: `/home/sachin/projects/Msc/big data/code/tableau_data.csv`
4. Click "Open"

### Step 2: Verify Data
1. Check that all 12 columns appear:
   - date, NDVI_mean, NDVI_std, NDVI_min, NDVI_max, NDVI_count
   - dataset, region, year, month, season, NDVI_class
2. Verify data types:
   - date: Date
   - NDVI values: Number (decimal)
   - year, month, NDVI_count: Number (whole)
   - season, NDVI_class, dataset, region: String

### Step 3: Create Calculated Fields (if needed)

**Prediction Error** (for regression visualizations):
1. Right-click in Data pane → "Create Calculated Field"
2. Name: "Prediction Error"
3. Formula: `[NDVI_mean] - [prediction]`

**NDVI Category Color**:
1. Create Calculated Field
2. Name: "NDVI Color"
3. Formula:
```
IF [NDVI_mean] < 0.1 THEN "Very Low"
ELSEIF [NDVI_mean] < 0.2 THEN "Low"
ELSEIF [NDVI_mean] < 0.3 THEN "Moderate"
ELSEIF [NDVI_mean] < 0.4 THEN "High"
ELSE "Very High"
END
```

---

## Visualization Recipes

### 1. Time Series Line Chart

**Purpose**: Show NDVI trends over time

**Steps**:
1. Drag `date` to Columns
2. Right-click on date → select "Month Year" (continuous)
3. Drag `NDVI_mean` to Rows
4. Drag `season` to Color
5. Add trend line: Right-click chart → "Trend Lines" → "Show Trend Lines"

**Customization**:
- Title: "NDVI Temporal Trends (1998-2013)"
- Format axis: Right-click Y-axis → "Format" → set to 2 decimal places
- Add reference line for mean: Right-click Y-axis → "Add Reference Line"

---

### 2. Seasonal Box Plot

**Purpose**: Compare NDVI distribution across seasons

**Steps**:
1. Drag `season` to Columns
2. Drag `NDVI_mean` to Rows
3. Click dropdown on `NDVI_mean` pill → Change to "Box and Whisker" chart
4. Right-click on `season` → "Sort" → "Manual" → Order: Winter, Spring, Summer, Autumn

**Customization**:
- Title: "NDVI Distribution by Season"
- Color: Assign colors to each season
  - Winter: Blue
  - Spring: Green
  - Summer: Yellow
  - Autumn: Orange

---

### 3. Yearly Trend with Confidence Bands

**Purpose**: Show long-term trends

**Steps**:
1. Drag `year` to Columns
2. Drag `NDVI_mean` to Rows
3. Change mark type to "Line"
4. Right-click chart → "Trend Lines" → "Show Trend Lines"
5. Right-click trend line → "Edit Trend Lines" → Check "Show Confidence Bands"

**Customization**:
- Add annotations for significant years
- Format trend line: Make it thicker, different color

---

### 4. Monthly Heatmap

**Purpose**: Show seasonal patterns across all years

**Steps**:
1. Drag `year` to Rows
2. Drag `month` to Columns
3. Drag `NDVI_mean` to Color
4. Drag `NDVI_mean` to Text (for labels)
5. Change mark type to "Square"
6. Format numbers in text to 2 decimals

**Color Scheme**:
- Click Color → "Edit Colors"
- Select "Orange-Blue Diverging" or "Green"
- Reverse colors if needed (blue = low, green = high)

---

### 5. NDVI Class Distribution (Pie Chart)

**Purpose**: Show proportion of vegetation levels

**Steps**:
1. Drag `NDVI_class` to Color
2. Drag `NDVI_class` to Columns
3. Drag "Number of Records" (from Measures) to Rows
4. Change to Pie chart: Marks dropdown → "Pie"
5. Drag `NDVI_class` to Label

**Customization**:
- Right-click `NDVI_class` → Sort by "Manual"
- Order: Very Low, Low, Moderate, High, Very High
- Color scheme: Red (Very Low) → Green (Very High)

---

### 6. Classification Confusion Matrix

**Purpose**: Show classification accuracy

**Data Source**: Use `classification_predictions.csv`

**Steps**:
1. Import classification_predictions.csv as additional data source
2. Drag `NDVI_class` to Rows
3. Drag `prediction` to Columns
4. Drag "Number of Records" to Color and Text
5. Change mark type to "Square"

**Customization**:
- Title: "Classification Confusion Matrix"
- Color: Darker = more records
- Add borders to squares
- Format text to show count

---

### 7. Actual vs Predicted (Regression)

**Purpose**: Visualize regression model accuracy

**Data Source**: Use `regression_predictions.csv`

**Steps**:
1. Import regression_predictions.csv
2. Drag `NDVI_mean` to Columns
3. Drag `prediction` to Rows
4. Change mark type to "Circle"
5. Drag `season` to Color
6. Add reference line: Right-click plot → "Add Reference Line"
   - Line: Y=X (slope 1, intercept 0)

**Customization**:
- Title: "Regression: Actual vs Predicted NDVI"
- Add trend line
- Calculate R² if not shown automatically

---

### 8. Cluster Characteristics

**Purpose**: Show distinct vegetation patterns

**Data Source**: Use `clustering_predictions.csv`

**Steps**:
1. Import clustering_predictions.csv
2. Drag `prediction` (cluster number) to Columns
3. Drag `NDVI_mean` to Rows
4. Change to Box and Whisker plot
5. Drag `season` to Color

**Alternative - Scatter Plot**:
1. Drag `month` to Columns
2. Drag `NDVI_mean` to Rows
3. Drag `prediction` to Color
4. Drag `NDVI_count` to Size

**Customization**:
- Title: "K-Means Clusters: Vegetation Patterns"
- Label clusters: 0=Low Veg, 1=Variable, 2=High Veg, 3=Moderate
- Use distinct colors for each cluster

---

### 9. Cluster Distribution by Season

**Purpose**: Show seasonal composition of clusters

**Steps**:
1. Drag `prediction` to Columns
2. Drag "Number of Records" to Rows
3. Drag `season` to Color
4. Change to Stacked Bar chart

**Customization**:
- Show percentages: Quick Table Calculation → "Percent of Total"
- Title: "Seasonal Distribution within Each Cluster"

---

### 10. Residual Plot (Regression Error)

**Purpose**: Analyze prediction errors

**Data Source**: regression_predictions.csv

**Steps**:
1. Create calculated field: `Residual = [NDVI_mean] - [prediction]`
2. Drag `NDVI_mean` to Columns
3. Drag `Residual` to Rows
4. Drag `season` to Color
5. Add reference line at Y=0

**Customization**:
- Title: "Regression Residuals"
- Add horizontal line at zero
- Look for patterns (should be random)

---

## Creating Dashboards

### Dashboard Layout Tips

1. **Create New Dashboard**: Click Dashboard → "New Dashboard"
2. **Set Size**: Standard (1000x800) or Automatic
3. **Drag Sheets**: From left panel to dashboard canvas
4. **Add Containers**: Use Horizontal/Vertical containers for organization

### Recommended Dashboard Structure

**Dashboard 1: Overview**
```
+------------------+------------------+
|   Time Series    |   Box Plot       |
|   (full width)   |   (by season)    |
+------------------+------------------+
|   Yearly Trend   |   Monthly        |
|                  |   Heatmap        |
+------------------+------------------+
```

**Dashboard 2: Classification**
```
+------------------+------------------+
| NDVI Class Dist  | Confusion Matrix |
| (pie chart)      | (heatmap)        |
+------------------+------------------+
|   Seasonal Classification           |
|   (stacked bar - full width)        |
+-------------------------------------+
```

**Dashboard 3: Regression**
```
+------------------+------------------+
| Actual vs        | Residual Plot    |
| Predicted        |                  |
+------------------+------------------+
| Prediction by Season                |
| (full width)                        |
+-------------------------------------+
```

**Dashboard 4: Clustering**
```
+------------------+------------------+
| Cluster Chars    | Cluster by       |
| (box plot)       | Season (stacked) |
+------------------+------------------+
| Cluster Scatter Plot                |
| (full width)                        |
+-------------------------------------+
```

### Dashboard Interactivity

1. **Add Filters**:
   - Right-click on dashboard → "Add Filter" → Select `year`, `season`, etc.
   - Make filters apply to all sheets or specific sheets

2. **Add Actions**:
   - Dashboard → "Actions" → "Add Action" → "Filter"
   - Select: "Select" as source sheet
   - This allows clicking on one chart to filter others

3. **Add Titles and Text**:
   - Drag "Text" object to dashboard
   - Add context, explanations, key findings

---

## Screenshot Guidelines for Report

### What to Capture:
1. Full dashboard view (not individual sheets)
2. Make sure titles are visible
3. Include legends and axes labels
4. Capture at high resolution

### How to Take Screenshots:
**In Tableau**:
- Dashboard → "Export Image"
- Format: PNG
- Resolution: High (300 DPI for print quality)

**For Report**:
- Each dashboard = 1 figure
- Number them: Figure 1, Figure 2, etc.
- Add captions explaining what is shown
- Reference in text: "As shown in Figure 1..."

---

## Common Issues & Solutions

### Issue: Date not recognized
**Solution**:
- Right-click date field → "Change Data Type" → "Date"

### Issue: Numbers showing as text
**Solution**:
- Right-click field → "Change Data Type" → "Number (decimal)"

### Issue: Colors not showing correctly
**Solution**:
- Make sure field is on Color shelf
- Edit colors: Right-click legend → "Edit Colors"

### Issue: Too many marks (slow performance)
**Solution**:
- Use filters to reduce data
- Aggregate data before importing
- Use extract instead of live connection

### Issue: Charts look cluttered
**Solution**:
- Remove gridlines: Format → Lines → Grid Lines → None
- Reduce number of labels
- Use tooltips instead of text labels

---

## Color Palettes Recommendation

### For NDVI Values:
- **Low to High**: Red → Yellow → Green
- Or: Brown → Yellow → Dark Green
- Tableau palette: "Red-Green Diverging"

### For Seasons:
- Winter: Light Blue (#A6CEE3)
- Spring: Light Green (#B2DF8A)
- Summer: Yellow (#FFFF99)
- Autumn: Orange (#FB9A99)

### For Clusters:
- Use Tableau's default "Tableau 10" palette
- Or assign: Blue, Orange, Green, Red

---

## Final Checklist

Before submitting:
- [ ] All visualizations have clear titles
- [ ] Axes are labeled
- [ ] Legends are visible and explanatory
- [ ] Color schemes are consistent across dashboards
- [ ] No overlapping text
- [ ] All filters are working
- [ ] Dashboards are visually balanced
- [ ] Screenshots are high resolution
- [ ] Figures are numbered in report
- [ ] All visualizations referenced in report text

---

## Exporting for Report

### Save Tableau Workbook:
1. File → Save As
2. Name: `NDVI_Analysis_Tableau.twbx` (packaged workbook)
3. Location: Same folder as your data

### Export Dashboards:
1. For each dashboard:
   - Dashboard → "Export Image"
   - Format: PNG
   - Resolution: High
   - Name: `Dashboard_1_Overview.png`, etc.

### Create PDF:
1. File → "Print to PDF"
2. Select all dashboards
3. One dashboard per page
4. Save as: `NDVI_Tableau_Visualizations.pdf`

---

## Time Management

Estimated time for Tableau work:
- Data import and prep: 15 min
- Creating individual visualizations: 2-3 hours
- Dashboard assembly: 1-2 hours
- Refinement and formatting: 1 hour
- Screenshots and export: 30 min

**Total: 5-7 hours**

Start with simple visualizations first, then refine!

---

**Good luck with your visualizations!** 📊✨
