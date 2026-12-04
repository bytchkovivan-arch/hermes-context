# Virellia 2.3 — Personal Baselines & Health Trends

## Scope
This increment extends the 2.2 health-history foundation with personal baseline concepts and trend/correlation presentation.

## Personal baseline
- Calculate a rolling personal reference from available user history, not population averages.
- For each metric retain sample count, window, median/mean, variability, last updated and data-source mix.
- Exclude missing values; flag sparse or inconsistent data.
- Baseline is descriptive, not a medical reference range or diagnosis.

Suggested starting windows:
- Sleep duration, resting heart rate, HRV, energy, stress and recovery: recent 28 days, requiring at least 14 valid daily observations.
- Activity/load: 28 days, with metric-specific coverage.
- Nutrition: summarize only days with meaningful food-log coverage; never infer a complete intake from partial logging.

## Trends
- Use 7/30/90-day views for daily/weekly change.
- Use 365-day monthly and 10-year quarterly aggregations from 2.2.
- Display metric, units, range, sample count, coverage and comparison to personal baseline.
- Mark incomplete periods and avoid filling missing data with zero.
- Explain that trend direction is descriptive and can be affected by season, device, illness, travel, medication and logging behavior.

## Relationship analysis
- Explore associations between sleep, activity/load, nutrition, stress, mood and energy only where overlapping observations exist.
- Show sample size and time window alongside any correlation.
- Do not claim causation, generate medical diagnoses or recommend medication changes.
- Avoid displaying correlations for very small samples; initial threshold: 14 paired observations, with a stronger warning for fewer than 30.

## UI concept
History screen:
1. Period selector: 90 days / 365 days / 10 years.
2. Metric selector.
3. Trend chart with personal baseline band.
4. Summary: current value, period average, direction, baseline difference.
5. Coverage badge and sample count.
6. “Possible relationships” card with disclaimer and link to source metrics.

## Hosting guidance
Development may run on a Windows PC, but that machine can be turned off. For 24/7 sync, API, database and AI photo analysis, deploy backend services to the existing Ubuntu 24.04 VPS or another always-on cloud host. Mobile app code and repository remain separate. Use Docker Compose for portability; keep secrets in environment configuration, not in source code.

## Status / limitations
This package inherits the 2.2 MVP codebase and adds the 2.3 product/technical specification. It is not a claim that full personal-baseline calculations, polished native charts, production hosting or device builds are completed. Those need implementation and tests as subsequent tasks.
