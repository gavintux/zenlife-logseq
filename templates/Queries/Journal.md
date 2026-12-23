categories:: [[Queries]]
tags:: #queries, #journal
description:: 日記、復盤與晨晚間書寫總覽查詢（取代 Obsidian Journal.base）

- # 📖 日記與復盤總覽（Journal）
	- ## 每日／每週／每月復盤
		- {{query (and (page-property :categories [[Journal]]) (or (page-tags [[review/daily]]) (page-tags [[review/weekly]]) (page-tags [[review/monthly]])))}}
	- ## 晨間與晚間書寫
		- {{query (or (page-tags [[reflect/thanks]]) (page-tags [[reflect/goodworks]]))}}
