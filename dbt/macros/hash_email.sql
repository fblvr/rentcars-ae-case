{% macro hash_email(column_name) %}
    CASE 
        WHEN {{ column_name }} IS NULL OR TRIM(CAST({{ column_name }} AS VARCHAR)) = '' THEN NULL
        ELSE SHA256(LOWER(TRIM(CAST({{ column_name }} AS VARCHAR))))
    END
{% endmacro %}
