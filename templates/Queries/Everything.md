categories:: [[Queries]]
tags:: #queries
description:: 全圖譜近期更新頁面與未完成任務總覽（取代 Obsidian Everything.base）

- # 🌌 全圖譜總覽（Everything）
	- ## 近期更新頁面（最近 30 頁）
		- #+BEGIN_QUERY
		  {:title [:h4 "近期更新頁面"]
		   :query [:find (pull ?p [*])
		           :where
		           [?p :block/name ?name]
		           [?p :block/properties ?props]
		           [(get ?props :updated) ?u]]
		   :result-transform (fn [result]
		                       (->> result
		                            (sort-by (fn [p] (str (get-in p [:block/properties :updated])))
		                                     #(compare %2 %1))
		                            (take 30)))
		   :table-view? true}
		  #+END_QUERY
	- ## 全圖譜進行中待辦（DOING / TODO）
		- {{query (task DOING TODO)}}
