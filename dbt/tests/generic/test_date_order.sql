{% test date_order(model, column_name, reference_column) %}
SELECT *
FROM {{ model }}
WHERE {{ column_name }} < {{ reference_column }}
  AND {{ column_name }} IS NOT NULL
  AND {{ reference_column }} IS NOT NULL
{% endtest %}
