categories:: [[Queries]]
tags:: #queries, #daily
description:: 當日建立或關聯筆記查詢視圖（取代 Obsidian Daily.base）

- # 📅 當日關聯筆記查詢
	- ## 今日建立的頁面
		- {{query (and (page-property :created <% today %>) (not (page-property :template)))}}
	- ## 今日所有未完成 TODO
		- {{query (and (task TODO DOING) <% today %>)}}
