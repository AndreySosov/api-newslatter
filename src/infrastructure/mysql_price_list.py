import pandas as pd

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine


class PriceList:

    def __init__(self, engine: AsyncEngine):
        self.engine = engine

    async def get_price_list(self) -> pd.DataFrame:
        # get price list only for МКС ООО and ПК ООО
        # only products on stock and with price > 0, count > 0
        sql = """SELECT tS.stock_name                                                     AS stock_name, \
                        tP.product_id                                                     AS product_id, \
                        IFNULL(tPD.name, '')                                              AS product_description_name, \
                        tB.name                                                           AS brand_name, \
                        tP.product_partno                                                 AS product_partno, \
                        tP.product_name                                                   AS product_name, \
                        IFNULL(tPB.product_barcode, '')                                   AS product_barcodes, \
                        IFNULL(tTRAN.product_count, 0) - IFNULL(tTRAN.product_reserve, 0) AS product_count, \
                        tPRICE.price_sale                                                 AS price
                 FROM (SELECT tP.id                     AS product_id, \
                              pOC.product_id_1C         AS product_id_1C, \
                              tPROD.stock_uid, \
                              tP.brand_id               AS brand_id, \
                              tP.product_description_id AS product_description_id, \
                              tP.partno                 AS product_partno, \
                              tP.long_name              AS product_name, \
                              tSV.employee_type_id \
                       FROM (SELECT tSO.stock_uid   AS stock_uid, \
                                    tSOP.product_id AS product_id \
                             FROM supplier_orders tSO \
                                      LEFT JOIN supplier_orders_products tSOP ON \
                                 tSO.uid = tSOP.supplier_order_uid \
                             WHERE \
                                 DATE (tSO.date_delivery) >= DATE(NOW())
            AND tSO.sum_of_shipment = 0.00
            AND tSOP.product_id != 0
            AND tSO.catch = 1 \
                       GROUP BY \
                           tSO.stock_uid, \
                           tSOP.product_id \
                       UNION ALL \
                       SELECT \
                           tPS.stock_uid AS stock_uid, tPS.product_id AS product_id \
                       FROM \
                           product_stock tPS \
                       GROUP BY \
                           tPS.stock_uid, \
                           tPS.product_id) tPROD \
                          LEFT JOIN stock_visible tSV ON \
                     tPROD.stock_uid = tSV.stock_uid \
                          LEFT JOIN product tP ON \
                     tPROD.product_id = tP.id \
                          LEFT JOIN (SELECT tPLS.product_id  AS product_id, \
                                            tPOCS.product_id AS product_id_1C \
                                     FROM partner_links tPLS \
                                              LEFT JOIN product_1C tPOCS ON \
                                         tPLS.article = tPOCS.product_id \
                                     WHERE tPOCS.deleted = 0 \
                                       AND tPLS.partner_id = 74 \
                                     GROUP BY tPLS.product_id) pOC ON \
                     tP.id = pOC.product_id
                 WHERE tSV.employee_type_id = employee_type_id
                   AND tP.deleted = 0
                   AND tP.product_description_id NOT IN (92)
                   AND LEFT (tP.name \
                     , 1) != '_'
                   AND LEFT (tP.name \
                     , 2) != 'Т_'
                 GROUP BY
                     tPROD.stock_uid,
                     tPROD.product_id ) tP
                     LEFT JOIN (
                 SELECT
                     tSO.stock_uid AS stock_uid, tSOP.product_id AS product_id, SUM (tSOP.product_count) AS product_count, SUM (IF(tSOP.assignment_uid = '', 0, tSOP.product_count)) AS product_reserve, DATEDIFF(tSO.date_delivery, NOW()) AS days, tSOP.product_price AS product_price, tSOP.product_price_sum AS product_price_sum
                 FROM
                     supplier_orders tSO
                     LEFT JOIN supplier_orders_products tSOP \
                 ON
                     tSO.uid = tSOP.supplier_order_uid
                 WHERE
                     DATE (tSO.date_delivery) >= DATE (NOW())
                   AND tSO.sum_of_shipment = 0.00
                   AND tSOP.product_id != 0
                   AND tSO.catch = 1
                 GROUP BY
                     tSO.stock_uid,
                     tSOP.product_id ) tTRAN \
                 ON
                     tP.product_id = tTRAN.product_id
                     AND tP.stock_uid = tTRAN.stock_uid
                     LEFT JOIN (
                     SELECT
                     tPS.stock_uid AS stock_uid,
                     tPS.product_id AS product_id,
                     tPS.product_count AS product_count,
                     tPS.product_reserve AS product_reserve
                     FROM
                     product_stock tPS ) tSTOCK ON
                     tP.product_id = tSTOCK.product_id
                     AND tP.stock_uid = tSTOCK.stock_uid
                     LEFT JOIN (
                     SELECT
                     tPL.product_id AS product_id,
                     SUM (IF(tPL.price_list_type_id = 1, tPL.price, 0)) AS price_vendor,
                     SUM (IF(tPL.price_list_type_id = 17, tPL.price, 0)) AS price_zak,
                     SUM (IF(tPL.price_list_type_id = 22, tPL.price, 0)) AS price_sale,
                     SUM (IF(tPL.price_list_type_id = 42, tPL.price, 0)) AS price_arrival
                     FROM
                     price_list tPL
                     WHERE
                     tPL.price_list_type_id IN ( 17, 22, 42)
                     AND tPL.price > 0
                     GROUP BY
                     tPL.product_id ) tPRICE ON
                     tP.product_id = tPRICE.product_id
                     LEFT JOIN stock tS ON
                     tS.stock_uid = tP.stock_uid
                     LEFT JOIN organization tOO ON
                     tS.stock_organization = tOO.id
                     LEFT JOIN product_stock_sebest tPSS ON
                     tS.stock_organization = tPSS.organization_uid
                     AND tP.product_id = tPSS.product_id
                     LEFT JOIN product_description tPD ON
                     tPD.id = tP.product_description_id
                     LEFT JOIN brand tB ON
                     tP.brand_id = tB.id
                     LEFT JOIN cache_product_segment_main tPS ON
                     tP.product_id = tPS.product_id
                     LEFT JOIN segment tSE ON
                     tPS.segment_id = tSE.id
                     LEFT JOIN employee tE ON
                     tSE.target_employee_id = tE.id
                     LEFT JOIN cache_product_turnover tCPT ON
                     tP.product_id = tCPT.product_id
                     LEFT JOIN cache_product_barcode tPB ON
                     tP.product_id = tPB.product_id
                     LEFT JOIN product_logistics tPL ON
                     tP.product_id = tPL.product_id
                     LEFT JOIN product_country tPC ON
                     tP.product_id = tPC.product_id
                     LEFT JOIN country tC ON
                     tPC.country_id = tC.id
                     LEFT JOIN setting tSET ON
                     tSET.command = 'price_list_cost'
                 WHERE
                     (tTRAN.product_id IS NOT NULL \
                    OR tSTOCK.product_id IS NOT NULL)
                     # 1) ТЕХНОАЛЬЯНС ООО (МКС --- 2) ИНТЕЛ ТЕХНОЛОДЖИ ООО (ПК)
                   AND tOO.id IN ('99f852de-fb9e-11ed-981f-005056af615c' \
                     , '74101f5a-4894-11ed-a90d-e1e749394502')
                   AND tS.stock_name IN (
                     'Основной ПК Горбушка' \
                     , 'Основной ПК Добролюбова' \
                     , 'Основной ПК Котляковская' \
                     , 'Основной МКС Добролюбова' \
                     , 'Основной МКС Горбуша' \
                     , 'Основной МКС Котляковская' \
                     , 'ВЭД ПК Добролюбова' \
                     , 'ВЭД ПК Котляковская'
                     )
                   AND IFNULL(tSTOCK.product_count \
                     , 0) \
                     > 0
                   AND tPRICE.price_sale \
                     > 0
                 ORDER BY
                     product_description_name; \
              """

        # with self.engine.connect() as conn:
        #     df_price_list = pd.read_sql(
        #         sql=sql,
        #         con=conn,
        #         columns=[
        #             "stock_name",
        #             "product_id",
        #             "product_description_name",
        #             "brand_name",
        #             "product_partno",
        #             "product_name",
        #             "product_barcodes",
        #             "product_count",
        #             "price"
        #         ]
        #     )
        async with self.engine.connect() as conn:
            result = await conn.execute(text(sql))
            rows = result.mappings().all()
            df_price_list = pd.DataFrame(rows)

        # translate product_count to *
        df_price_list["product_count"] = df_price_list["product_count"].apply(lambda _count: self.lurk_count(_count))

        df_price_list.rename(
            {
                "stock_name": "Склад",
                "product_id": "Артикул",
                "product_description_name": "Тип",
                "brand_name": "Бренд",
                "product_partno": "Партномер",
                "product_name": "Название",
                "product_barcodes": "Штрихкод",
                "product_count": "Кол-во",
                "price": "Цена"
            },
            inplace=True,
            axis="columns"
        )

        return df_price_list

    @staticmethod
    def lurk_count(count: int) -> str:
        # we need to lurk real count cause of this price list literally public
        # so company won't show real count to concurrents and client by some reasons
        match count:
            case _ as _count if _count in range(10):
                return "*"
            case _ as _count if _count in range(10, 100):
                return "**"
            case _ as _count if _count in range(100, 100_000_000_000):
                return "***"
        return ""
