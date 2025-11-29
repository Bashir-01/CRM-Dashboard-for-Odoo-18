/** @odoo-module **/
import { loadBundle } from "@web/core/assets";
import { useService } from "@web/core/utils/hooks";
import { Component, onWillStart,onWillUpdateProps, useRef, onMounted } from  "@odoo/owl";

export class ChartRenderer extends Component {
  setup() {
        this.chartRef = useRef("chart");
        this.chart = null;
        onWillStart(async () => await loadBundle("web.chartjs_lib"));

        onMounted(()=>this.renderChart())

        onWillUpdateProps(nextProps=>{
            this.renderChart(nextProps);
        })
  }

  renderChart(props = this.props){
              if(this.chart){
                this.chart.destroy();
              }

              const hasData = props.datasets && props.datasets.length > 0 && props.datasets[0].data.some(v => v > 0);

              const chartData = hasData
              ? {
                  labels: props.labels,
                  datasets: props.datasets,
                }
              : {
                  labels: ["No Data"],
                  datasets: [
                    {
                      label: "No Data",
                      data: [1],
                      backgroundColor: ["#d3d3d3"],
                    }
                  ],
                };

                const scales =
                props.type === "bar" || props.type === "line"
                    ? {
                          y: {
                              ticks: {
                                  precision: 0,
                              },
                          },
                      }
                : undefined;

                this.chart = new Chart(this.chartRef.el, {
                    type: props.type,
                    data: chartData,
                    options: {
                        responsive: true,
                        plugins: {
                            legend: {
                                position: 'bottom',
                            },
                            title: {
                                display: true,
                                position: 'bottom',
                            },
                        },
                        scales
                    },
            });
  }

}

ChartRenderer.template = "crm_dashboard.ChartRenderer";
