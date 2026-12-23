- Card Template
  template:: Card
  template-including-parent:: false
	- categories:: [[People]]
	  type::
	  created:: <% today %>
	  updated:: <% today %>
	  first-met:: <% today %>
	  last:: <% today %>
	  met-dates:: <% today %>
	  met-context::
	  alias::
	  org::
	  department::
	  job-title::
	  mobile::
	  phone::
	  email::
	  line-id::
	  website::
	  loc::
	  address::
	  topics::
	  introduced-by::
	  cover::
	  card-back::
	  description::
	  related::
	  tags:: #contact
	- ## 名片原圖
	  collapsed:: true
		- （尚未附上名片圖檔）
	- ## 快速聯絡
		- **組織／職稱**：
		- **手機**：
		- **市話**：
		- **Email**：
		- **LINE**：
		- **地址**：
		- **網站**：
	- ## 見面與互動紀錄
		- **<% today %>｜初次見面**：
			- **場景**：
			- **互動重點**：
			- **後續跟進**：
	- ## 備註與記憶點
		-
	- ## 相關會議
		- {{query (and (page-property :categories [[Meetings]]) <% current page %>)}}
