categories:: [[Queries]]
tags:: #queries, #books

- # 📚 書籍總覽查詢（Books Query）
	- #+BEGIN_QUERY
	  {:title [:h4 "所有書籍"]
	   :query [:find (pull ?p [*])
	           :where
	           [?p :block/properties ?props]
	           [(get ?props :categories) ?cats]
	           [(contains? ?cats "Books")]]
	   :table-view? true}
	  #+END_QUERY
