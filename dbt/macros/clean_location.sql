{% macro clean_location(column_name) %}
    CASE 
        WHEN LOWER(TRIM(CAST({{ column_name }} AS VARCHAR))) = 'rio de janeiro' THEN 'Rio de Janeiro'
        WHEN LOWER(TRIM(CAST({{ column_name }} AS VARCHAR))) IN ('florianópolis', 'florianopolis') THEN 'Florianópolis'
        WHEN LOWER(TRIM(CAST({{ column_name }} AS VARCHAR))) IN ('são paulo', 'sao paulo') THEN 'São Paulo'
        WHEN {{ column_name }} IS NULL OR TRIM(CAST({{ column_name }} AS VARCHAR)) = '' THEN NULL
        ELSE TRIM(CAST({{ column_name }} AS VARCHAR))
    END
{% endmacro %}
