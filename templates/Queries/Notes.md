categories:: [[Queries]]
tags:: #queries, #notes
description:: 所有筆記與常青筆記篩選視圖（取代 Obsidian Notes.base）

- # 📝 筆記總覽（Notes）
	- ## 🌲 常青筆記（Evergreen，status = 🌲）
		- #+BEGIN_QUERY
		  {:title [:h4 "常青筆記 (🌲)"]
		   :query [:find (pull ?p [*])
		           :where
		           [?p :block/properties ?props]
		           [(get ?props :categories) ?cats]
		           [(contains? ?cats "Notes")]
		           [(get ?props :status) ?st]
		           [(= ?st "🌲")]]
		   :table-view? true}
		  #+END_QUERY
	- ## 全部筆記
		- {{query (and (page-property :categories [[Notes]]) (not (page-property :template)))}}
