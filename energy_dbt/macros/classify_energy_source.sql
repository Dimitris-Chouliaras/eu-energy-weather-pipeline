-- Classify raw Energy-Charts production_type strings into clean analytical groups
{% macro classify_energy_source(column_name) %}
    CASE
        WHEN {{ column_name }} IN (
            'Solar',
            'Wind onshore',
            'Wind offshore',
            'Hydro Run-of-River',
            'Hydro water reservoir',
            'Biomass',
            'Geothermal'
        ) THEN 'renewable'

        WHEN {{ column_name }} IN (
            'Fossil brown coal / lignite',
            'Fossil coal-derived gas',
            'Fossil gas',
            'Fossil hard coal',
            'Fossil oil'
        ) THEN 'fossil'

        WHEN {{ column_name }} = 'Nuclear' THEN 'nuclear'

        WHEN {{ column_name }} IN (
            'Battery',
            'Hydro pumped storage',
            'Waste',
            'Others'
        ) THEN 'other_generation'

        WHEN {{ column_name }} IN (
            'Load',
            'Residual load',
            'Cross border electricity trading',
            'Battery Consumption',
            'Hydro pumped storage consumption',
            'Renewable share of generation',
            'Renewable share of load'
        ) THEN 'system_metric'

        ELSE 'unmapped'
    END
{% endmacro %}