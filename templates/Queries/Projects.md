categories:: [[Queries]]
tags:: #queries, #projects
description:: 專案清單總覽查詢（取代 Obsidian Projects.base）

- # 🚀 專案清單總覽（Projects）
	- #+BEGIN_QUERY
	  {:title [:h4 "所有專案"]
	   :query [:find (pull ?p [*])
	           :where
	           [?p :block/properties ?props]
	           [(get ?props :categories) ?cats]
	           [(contains? ?cats "Projects")]]
	   :result-transform (fn [result]
	                       (sort-by (fn [p] (str (get-in p [:block/properties :start])))
	                                #(compare %2 %1)
	                                result))
	   :table-view? true}
	  #+END_QUERY
	- ## 專案未完成任務
		- {{query (and (task TODO DOING) (page-property :categories [[Projects]]))}}
