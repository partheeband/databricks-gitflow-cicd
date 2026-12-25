TABLE_CONFIGS = {
    "bandas_preco": {
        "source_table": "PROD_LATAM_LAGUNA.NONCURATED_ACCESS.VW_RGM__BANDAS_PRECO",
        "target_table": "rgm_datacube_raw.vw_rgm__bandas_preco",
        "query": (
            'SELECT "Valido desde", "EAN", "Canal Banda", "UF", "Banda Oferta", "Banda Regular" '
            'FROM PROD_LATAM_LAGUNA.NONCURATED_ACCESS.VW_RGM__BANDAS_PRECO '
            "WHERE SUBSTR(\"Valido desde\", 1, 4) >= '2024'"
        ),
        "write_mode": "overwrite",
    },
    # Preserve rows needed by any silver consumer, including unparseable years.
    "scanntech_sellout_daily": {
        "source_table": "PROD_LATAM_LAGUNA.LATAM_ACCESS.BRAZIL_SCANNTECH_SELLOUT_DAILY",
        "target_table": "rgm_datacube_raw.brazil_scanntech_sellout_daily",
        "query": (
            'SELECT "SK_CALENDAR_CODE", "CALENDAR_YEAR_CODE", "PRODUCT_MATERIAL_CODE", '
            '"PRODUCT_EAN_CODE", "PRODUCT_GMC_CODE", "CUSTOMER_EFFECTIVE_CUSTOMER_CODE", '
            '"CUSTOMER_DISTRIBUTION_CHANNEL_CODE", "CUSTOMER_SALES_ORGANIZATION_CODE", '
            '"CUSTOMER_SCAN_DISTRIBUTION_CHANNEL_NAME", "RETAILER_STATE_NAME", "COD_PDV", '
            '"MT_EACH_QUANTITY", "MT_BOX_QUANTITY", "MT_CUSTOMER_LOCAL_CURRENCY" '
            "FROM PROD_LATAM_LAGUNA.LATAM_ACCESS.BRAZIL_SCANNTECH_SELLOUT_DAILY "
            "WHERE CUSTOMER_SALES_ORGANIZATION_CODE = 'BR01' "
            "AND (CUSTOMER_DISTRIBUTION_CHANNEL_CODE = '10' "
            "OR (COD_PDV IS NOT NULL AND PRODUCT_GMC_CODE IS NOT NULL)) "
            "AND CALENDAR_YEAR_CODE IS NOT NULL "
            "AND (TRY_TO_NUMBER(CALENDAR_YEAR_CODE) >= LEAST(2024, YEAR(CURRENT_DATE()) - 2) "
            "OR YEAR(TRY_TO_DATE(CALENDAR_YEAR_CODE)) >= LEAST(2024, YEAR(CURRENT_DATE()) - 2) "
            "OR (TRY_TO_NUMBER(CALENDAR_YEAR_CODE) IS NULL AND TRY_TO_DATE(CALENDAR_YEAR_CODE) IS NULL))"
        ),
        "write_mode": "overwrite",
    },
    # Preserve rows needed by any silver consumer, including unparseable years.
    "sellout_monthly": {
        "source_table": "PROD_LATAM_LAGUNA.LATAMANALYTICAL_ACCESS.VW_LATAM_SELLOUT_MONTHLY",
        "target_table": "rgm_datacube_raw.vw_latam_sellout_monthly",
        "query": (
            'SELECT "SK_COUNTRY_CODE", "SK_CALENDAR_CODE", "YEAR_REFERENCE_DATE", "DORGVT", '
            '"GCC_CUSTOMER_CODE", "GCC_CHANNEL_L1_NAME", "STORE_CODE", "EANUPC", "DPRODU", "GMC_CODE", '
            '"VOLUME", "VALUE_LC", "SOURCE", "VALUE_USD", "INVENTORY_EACH" '
            "FROM PROD_LATAM_LAGUNA.LATAMANALYTICAL_ACCESS.VW_LATAM_SELLOUT_MONTHLY "
            "WHERE SK_COUNTRY_CODE = 'BR' AND DORGVT = 'BR01' "
            "AND (UPPER(TRIM(SOURCE)) IN ('SELLOUT', 'INVENTORY') "
            "OR (STORE_CODE IS NOT NULL AND GMC_CODE IS NOT NULL)) "
            "AND YEAR_REFERENCE_DATE IS NOT NULL "
            "AND (TRY_TO_NUMBER(YEAR_REFERENCE_DATE::VARCHAR) >= LEAST(2024, YEAR(CURRENT_DATE()) - 2) "
            "OR YEAR(TRY_TO_DATE(YEAR_REFERENCE_DATE::VARCHAR)) >= LEAST(2024, YEAR(CURRENT_DATE()) - 2) "
            "OR (TRY_TO_NUMBER(YEAR_REFERENCE_DATE::VARCHAR) IS NULL "
            "AND TRY_TO_DATE(YEAR_REFERENCE_DATE::VARCHAR) IS NULL))"
        ),
        "write_mode": "overwrite",
    },
    "iqvia": {
        "source_table": "PROD_LATAM_LAGUNA.LATAM_ACCESS.V_IQVIA_FMB_ON_OFF",
        "target_table": "rgm_datacube_raw.v_iqvia_fmb_on_off",
        "query": (
            'SELECT "date_period", "category", "Descricao Canal", "Marca Harmonizada", '
            '"C\u00f3digo do Produto", "Descricao Longa do Produto", "Fabricante Harmonizado", '
            '"Classe Terapeutica I", "Classe Terapeutica II", "Forma I", "EAN", "Regiao", "Estado", '
            '"Regiao do Pais", "Valor Unidades", "Valor Doses", "Valor Total Pre\u00e7o Consumo (R$)" '
            'FROM PROD_LATAM_LAGUNA.LATAM_ACCESS.V_IQVIA_FMB_ON_OFF '
            'WHERE "date_period" >= DATE_FROM_PARTS(LEAST(2024, YEAR(CURRENT_DATE()) - 2), 1, 1)'
        ),
        "write_mode": "overwrite",
    },
    "retail": {
        "source_table": "PROD_LATAM_LAGUNA.LATAM_ACCESS.V_RETAIL_LATAM",
        "target_table": "rgm_datacube_raw.v_retail_latam",
        "query": (
            'SELECT "PERIOD DATE", "COUNTRY", "TAG", "PRODUCT LONG DESC", "MANUFACTURER", '
            '"LOCAL CATEGORY", "LOCAL SEGMENT", "LOCAL BRAND", "FORM", "SIZE", "EAN", '
            '"LOCAL MANUFACTURER", "SUB BRAND", "CHANNEL", "CHANNEL REGION", "VALUE", "VOLUME", '
            '"EQUIVALENT_VOLUME", "UNITS", "WEIGHTED DISTRIBUTION", "NUMERIC DISTRIBUTION", '
            '"TPR_numeric_distribution", "TPR_weighted_distribution", "TPR_volume", "TPR_sales_unit", '
            '"TPR_sales_value_lc" '
            'FROM PROD_LATAM_LAGUNA.LATAM_ACCESS.V_RETAIL_LATAM '
            "WHERE UPPER(COUNTRY) = 'BRAZIL' "
            'AND "PERIOD DATE" >= DATE_FROM_PARTS(LEAST(2024, YEAR(CURRENT_DATE()) - 2), 1, 1)'
        ),
        "write_mode": "overwrite",
    },
    "product": {
        "source_table": "prod_latam_laguna.latam_access.vw_sap_mat_master_data_product",
        "target_table": "rgm_datacube_raw.vw_sap_mat_master_data_product",
        "query": (
            'SELECT "SK_PRODUCT_MDM_CODE", "DESMAT", "SALESORG", "DISTR_CHAN", "PLANT", "DIVISION", '
            '"MATL_TYPE", "PROD_HIER", "EANUPC", "MATERIAL_GRP_NAME", "BASE_UOM_1", "PROFIT_CTR", '
            '"PROFIT_CTR_DES", "BIC_CA_MTSTB", "DEMAJR", "DEMINR", "DEFRAN", "DESBFR", "DEL_FLAG", '
            '"R3DES1", "R3DES2", "R3DES3", "R3DES4", "R3DES5", "FRANCHISE_NAME", "GROUP_NAME", '
            '"FAMILY_NAME", "PRODUCT_NAME", "VERSION_NAME", "GMC_REGION", "GMC_CODE", '
            '"GMC_MATERIAL_TYPE", "GMC_EAN_UPC", "GMC_DESCRIPTION", "GMC_SUBCATEGORY_NAME", '
            '"GMC_INGREDIENT_NAME", "GMC_SHAPE_NAME", "GMC_FORM_NAME", "GMC_SIZE_NAME", '
            '"GMC_PACKAGE_NAME", "GMC_UOM_NAME", "GMC_P1_BUSINESS_SEGMENT", "GMC_P2_NEED_STATE", '
            '"GMC_P3_BRAND_CATEGORY", "GMC_P4_BRAND_CATEGORY", "GMC_B1_BRAND", "GMC_B2_SUBBRAND", '
            '"GMC_C3_NEED_STATE", "GMC_C4_CATEGORY", "GMC_C5_SUBCATEGORY", "MATERIAL_CREATED_ON" '
            'FROM prod_latam_laguna.latam_access.vw_sap_mat_master_data_product'
        ),
        "write_mode": "overwrite",
    },
    "pricelist_by_customer": {
        "source_table": "PROD_LATAM_LAGUNA.NONCURATED_ACCESS.TBL_FACT_BRAZIL_PRICELIST_BY_CUSTOMER",
        "target_table": "rgm_datacube_raw.tbl_fact_brazil_pricelist_by_customer",
        "query": (
            'SELECT "DISTRIBUTION_CHANNEL_CODE", "DISTRIBUTION_CHANNEL_NAME", "PAR_ID", "EAN", '
            '"FAMILY_NAME", "MATNR", "PR00", "PR00_UNIT", "GROSSPRICE", "GROSSPRICE_UNIT", '
            '"GROSSSALESPLACED", "PERIODMONTH" '
            "FROM PROD_LATAM_LAGUNA.NONCURATED_ACCESS.TBL_FACT_BRAZIL_PRICELIST_BY_CUSTOMER "
            "WHERE TRY_TO_NUMBER(SUBSTR(PERIODMONTH, 1, 4)) >= "
            "LEAST(2024, YEAR(CURRENT_DATE()) - 2)"
        ),
        "write_mode": "overwrite",
    },
    "sellin_report": {
        "source_table": "PROD_LATAM_LAGUNA.LATAM_ACCESS.BRAZIL_SELLIN_REPORT",
        "target_table": "rgm_datacube_raw.brazil_sellin_report",
        "query": (
            'SELECT "CODIGO_BUSCA_CALENDARIO", "ANO_CALENDARIO", "ANO_MES_CALENDARIO", "MES_CALENDARIO", '
            '"MES_POR_EXTENSO_CALENDARIO", "CODIGO_MATERIAL_PRODUTO", "EAN_PRODUTO", '
            '"MANUALHIERARCHY_MATERIAL_CODE", "CODIGO_CLIENTE", "CODIGO_CANAL_DISTRIBUICAO_CLIENTE", '
            '"CODIGO_ORGANIZACAO_VENDAS_CLIENTE", "MT_GROSS_SALES_PLACED_CURRENCY", '
            '"MT_NET_SALES_CURRENCY", "MT_MKT_PLACED_QUANTITY" '
            "FROM PROD_LATAM_LAGUNA.LATAM_ACCESS.BRAZIL_SELLIN_REPORT "
            "WHERE CODIGO_ORGANIZACAO_VENDAS_CLIENTE = 'BR01' "
            "AND CODIGO_CANAL_DISTRIBUICAO_CLIENTE = '10' "
            "AND ANO_CALENDARIO IS NOT NULL "
            "AND (TRY_TO_NUMBER(ANO_CALENDARIO) >= LEAST(2024, YEAR(CURRENT_DATE()) - 2) "
            "OR TRY_TO_NUMBER(ANO_CALENDARIO) IS NULL)"
        ),
        "write_mode": "overwrite",
    },
}
