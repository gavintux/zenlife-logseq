categories:: [[Queries]]
tags:: #queries, #meetings

- # 🤝 會議紀錄總覽查詢（Meetings Query）
	- #+BEGIN_QUERY
	  {:title [:h4 "所有會議紀錄"]
	   :query [:find (pull ?p [*])
	           :where
	           [?p :block/properties ?props]
	           [(get ?props :categories) ?cats]
	           [(contains? ?cats "Meetings")]]
	   :result-transform (fn [result]
	                       (sort-by (fn [p] (str (get-in p [:block/properties :created])))
	                                #(compare %2 %1)
	                                result))
	   :table-view? true}
	  #+END_QUERY
