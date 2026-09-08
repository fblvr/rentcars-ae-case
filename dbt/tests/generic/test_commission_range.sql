{% test commission_range(model, column_name, min_value=0.05, max_value=0.30) %}
SELECT *
FROM {{ model }}
WHERE {{ column_name }} < {{ min_value }}
   OR {{ column_name }} > {{ max_value }}
{% endtest %}
