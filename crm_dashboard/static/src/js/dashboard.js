/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Tile } from "./tile"
import { ChartRenderer } from "./chart"
import { Component, onWillStart, useRef, onMounted, useState } from  "@odoo/owl";
import { loadJS } from "@web/core/assets";
import { user } from "@web/core/user";
const actionRegistry = registry.category("actions");
class CrmDashboard extends Component {
  setup() {
        console.log(user.userId)
        super.setup();
        this.orm = useService('orm');
        this.action = useService("action");
        this.state = useState({
            tileData :[],
            lostData : [],
            activityData : [],
            mediumData : [],
            campaignData : [],
            tableData : [],
        })
        this._fetch_data();
        this._fetch_graph_data();

  }

  async _fetch_data(filter){
     if(filter == null){
        filter = 'yearly';
     }
     this.state.tileData = await this.orm.call("crm.lead", "get_tiles_data", [], {filter});

  }

  async _fetch_graph_data(filter){
        if(filter == null){
            filter = 'yearly';
        }
        let lost_data = await this.orm.call("crm.lead", "get_lost_graph_data", [],{filter});
        let activity_data = await this.orm.call("crm.lead", "get_activity_graph_data", [],{filter});
        let medium_data = await this.orm.call("crm.lead", "get_medium_graph_data", [],{filter});
        let campaign_data = await this.orm.call("crm.lead", "get_campaign_graph_data", [],{filter});
        this.state.tableData = await this.orm.call("crm.lead", "get_table_data", [],{filter});
        this.state.tableData.hover = false

        const COLORS = [
        "#4e79a7",
        "#f28e2b",
        "#e15759",
        "#76b7b2",
        "#59a14f",
        "#edc948",
        "#af7aa1",
        ];

        this.state.lostData.hover = false,
        this.state.lostData.labels = lost_data.map(item => item.label);
        this.state.lostData.datasets = [
            {
                label: "Lost Leads",
                data: lost_data.map(item => item.lost_leads),
                backgroundColor: COLORS[2],
            },
            {
                label: "Lost Opportunities",
                data: lost_data.map(item => item.lost_opps),
                backgroundColor: COLORS[0],
            },
        ];

        this.state.activityData.hover = false,
        this.state.activityData.labels = activity_data.map(item => item.label);
        this.state.activityData.datasets = [
            {
                label: "Activities",
                data: activity_data.map(item => item.done_activities),
                backgroundColor: COLORS.slice(0, activity_data.length),
            },
        ];

        this.state.mediumData.hover = false,
        this.state.mediumData.labels = medium_data.map(item => item.label);
        this.state.mediumData.datasets = [
            {
                label: "Leads",
                data: medium_data.map(item => item.count),
                backgroundColor: COLORS.slice(0, medium_data.length),
            },
        ];

        this.state.campaignData.hover = false,
        this.state.campaignData.labels = campaign_data.map(item => item.label);
        this.state.campaignData.datasets = [
            {
                label: "Leads",
                data: campaign_data.map(item => item.count),
                borderColor: COLORS[1],
                backgroundColor: COLORS[1] + "33",
                tension: 0.3,
                fill: true,
                pointBackgroundColor: COLORS[1],
                pointBorderColor: "#fff",
                pointHoverRadius: 6,
            },
        ];


  }

  async dateFilter(filter,domain){
       let data = await this.orm.call("crm.lead", "filter_data", [], {filter});
       let start = data.start
       let end = data.end
       domain.push(["create_date",">=",start])
       domain.push(["create_date","<=",end])
       return domain
  }

  async getLeadsAction() {
        let user_id = user.userId;
        let domain = [["type","=","lead"]]
        this.isManager = await user.hasGroup("crm_dashboard.crm_manager_access");
        if(!this.isManager){
            domain.push(["user_id",'=',user_id])
        }
        if(this.filter){
           domain = await this.dateFilter(this.filter,domain)
        }
        return this.action.doAction({
            type: "ir.actions.act_window",
                    name: "My Leads",
                    res_model: "crm.lead",
                    views: [[false, "list"],
                            [false, "form"],
                            ],
                    domain : domain,
       });

    }

  async getOpportunitiesAction() {
        let user_id = user.userId;
        let domain = [["type","=","opportunity"]]
        this.isManager = await user.hasGroup("crm_dashboard.crm_manager_access");
        if(!this.isManager){
            domain.push(["user_id",'=',user_id])
        }
        if(this.filter){
           domain = await this.dateFilter(this.filter,domain)
        }
        return this.action.doAction({
            type: "ir.actions.act_window",
                    name: "My Opportunities",
                    res_model: "crm.lead",
                    views: [[false, "list"],
                            [false, "form"],
                            ],
                    domain : domain,


       });
    }

  onFilterChanged(ev) {

        this.filter = ev.target.value;
        this._fetch_data(this.filter);
        this._fetch_graph_data(this.filter);
    }
}
CrmDashboard.template = "my_module.CrmDashboard";
CrmDashboard.components = { Tile, ChartRenderer }

actionRegistry.add("crm_dashboard_tag", CrmDashboard);
