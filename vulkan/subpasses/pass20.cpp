// C++17, Vulkan 1.1. Run from the directory containing tri.vert.spv, fill.frag.spv and read.frag.spv.
#include <vulkan/vulkan.h>
#include <vector>
#include <cmath>
#include <cstring>
#include <fstream>
#include <iostream>
#include <algorithm>
#include <stdexcept>
#include <cstdint>
#define CHECK(call) do { VkResult status=(call); if(status!=VK_SUCCESS) throw std::runtime_error(#call); } while(0)
int main() try {
    VkApplicationInfo app{VK_STRUCTURE_TYPE_APPLICATION_INFO};
    app.apiVersion=VK_API_VERSION_1_1;
    VkInstanceCreateInfo ic{VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO};
    ic.pApplicationInfo=&app;
    VkInstance inst;
    CHECK(vkCreateInstance(&ic,nullptr,&inst));
    uint32_t n=0;
    CHECK(vkEnumeratePhysicalDevices(inst,&n,nullptr));
    std::vector<VkPhysicalDevice> devices(n);
    CHECK(vkEnumeratePhysicalDevices(inst,&n,devices.data()));
    VkPhysicalDevice gpu=VK_NULL_HANDLE;
    uint32_t family=0;
    for(auto g:devices) {
        VkPhysicalDeviceProperties prop;
        vkGetPhysicalDeviceProperties(g,&prop);
        if(prop.apiVersion<VK_API_VERSION_1_1) continue;
        vkGetPhysicalDeviceQueueFamilyProperties(g,&n,nullptr);
        std::vector<VkQueueFamilyProperties> qp(n);
        vkGetPhysicalDeviceQueueFamilyProperties(g,&n,qp.data());
        for(uint32_t j=0;j<n;j++) if(qp[j].queueFlags&VK_QUEUE_GRAPHICS_BIT) {
            gpu=g; family=j; break;
        }
        if(gpu) break;
    }
    if(!gpu) throw std::runtime_error("No Vulkan 1.1 graphics queue");
    VkPhysicalDeviceSubgroupProperties sub{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SUBGROUP_PROPERTIES};
    VkPhysicalDeviceProperties2 props{VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PROPERTIES_2};
    props.pNext=&sub;
    vkGetPhysicalDeviceProperties2(gpu,&props);
    std::cout<<props.properties.deviceName<<" subgroupSize="<<sub.subgroupSize<<"\n";
    float priority=1;
    VkDeviceQueueCreateInfo qi{VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO};
    qi.queueFamilyIndex=family; qi.queueCount=1; qi.pQueuePriorities=&priority;
    VkDeviceCreateInfo dc{VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO};
    dc.queueCreateInfoCount=1; dc.pQueueCreateInfos=&qi;
    VkDevice dev;
    CHECK(vkCreateDevice(gpu,&dc,nullptr,&dev));
    VkQueue queue;
    vkGetDeviceQueue(dev,family,0,&queue);
    VkBufferCreateInfo bi{VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO};
    bi.size=96*96*4; bi.usage=VK_BUFFER_USAGE_TRANSFER_DST_BIT;
    VkBuffer buf;
    CHECK(vkCreateBuffer(dev,&bi,nullptr,&buf));
    VkMemoryRequirements req;
    vkGetBufferMemoryRequirements(dev,buf,&req);
    VkPhysicalDeviceMemoryProperties mp;
    vkGetPhysicalDeviceMemoryProperties(gpu,&mp);
    VkMemoryAllocateInfo ai{VK_STRUCTURE_TYPE_MEMORY_ALLOCATE_INFO};
    ai.allocationSize=req.size;
    const auto flags=VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT|VK_MEMORY_PROPERTY_HOST_COHERENT_BIT;
    uint32_t type=0;
    while(type<mp.memoryTypeCount && (!(req.memoryTypeBits&(1u<<type)) ||
           (mp.memoryTypes[type].propertyFlags&flags)!=flags)) ++type;
    if(type==mp.memoryTypeCount) throw std::runtime_error("Need host-visible coherent memory");
    ai.memoryTypeIndex=type;
    VkDeviceMemory mem;
    CHECK(vkAllocateMemory(dev,&ai,nullptr,&mem));
    CHECK(vkBindBufferMemory(dev,buf,mem,0));
    void* ptr;
    CHECK(vkMapMemory(dev,mem,0,bi.size,0,&ptr));

    constexpr uint32_t W=96,H=96;
    VkImage img[3]; VkImageView view[3]; VkDeviceMemory backing[3];
    VkAttachmentDescription att[3]{};
    for(int i=0;i<3;i++){
        VkImageCreateInfo ci{VK_STRUCTURE_TYPE_IMAGE_CREATE_INFO};
        ci.imageType=VK_IMAGE_TYPE_2D; ci.format=VK_FORMAT_R8G8B8A8_UINT;
        ci.extent={W,H,1}; ci.mipLevels=ci.arrayLayers=1; ci.samples=VK_SAMPLE_COUNT_1_BIT;
        ci.usage=VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT |
            (i==2?VK_IMAGE_USAGE_TRANSFER_SRC_BIT:VK_IMAGE_USAGE_INPUT_ATTACHMENT_BIT);
        CHECK(vkCreateImage(dev,&ci,nullptr,&img[i]));
        vkGetImageMemoryRequirements(dev,img[i],&req);
        uint32_t t=0;
        while(t<mp.memoryTypeCount && !(req.memoryTypeBits&(1u<<t))) ++t;
        if(t==mp.memoryTypeCount) throw std::runtime_error("No compatible image memory");
        ai.memoryTypeIndex=t; ai.allocationSize=req.size;
        CHECK(vkAllocateMemory(dev,&ai,nullptr,&backing[i]));
        CHECK(vkBindImageMemory(dev,img[i],backing[i],0));
        VkImageViewCreateInfo iv{VK_STRUCTURE_TYPE_IMAGE_VIEW_CREATE_INFO};
        iv.image=img[i]; iv.viewType=VK_IMAGE_VIEW_TYPE_2D; iv.format=ci.format;
        iv.subresourceRange={VK_IMAGE_ASPECT_COLOR_BIT,0,1,0,1};
        CHECK(vkCreateImageView(dev,&iv,nullptr,&view[i]));
        att[i].format=ci.format;att[i].samples=ci.samples;
        att[i].loadOp=VK_ATTACHMENT_LOAD_OP_DONT_CARE;
        att[i].storeOp=i==2?VK_ATTACHMENT_STORE_OP_STORE:VK_ATTACHMENT_STORE_OP_DONT_CARE;
        att[i].initialLayout=VK_IMAGE_LAYOUT_UNDEFINED;
        att[i].finalLayout=i==2?VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL:VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL;
    }
    const auto color=VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL;
    const auto read=VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL;
    VkAttachmentReference out[]={{0,color},{1,color},{2,color}};
    VkAttachmentReference in[]={{1,read},{0,read}};
    VkSubpassDescription sp[2]{};
    sp[0].colorAttachmentCount=2;sp[0].pColorAttachments=out;
    sp[1].inputAttachmentCount=2;sp[1].pInputAttachments=in;
    sp[1].colorAttachmentCount=1;sp[1].pColorAttachments=out+2;
    VkSubpassDependency deps[]={
        {0,1,VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT,VK_PIPELINE_STAGE_FRAGMENT_SHADER_BIT,
         VK_ACCESS_COLOR_ATTACHMENT_WRITE_BIT,VK_ACCESS_INPUT_ATTACHMENT_READ_BIT,VK_DEPENDENCY_BY_REGION_BIT},
        {1,VK_SUBPASS_EXTERNAL,VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT,VK_PIPELINE_STAGE_TRANSFER_BIT,
         VK_ACCESS_COLOR_ATTACHMENT_WRITE_BIT,VK_ACCESS_TRANSFER_READ_BIT,0}};
    VkRenderPassCreateInfo rp{VK_STRUCTURE_TYPE_RENDER_PASS_CREATE_INFO};
    rp.attachmentCount=3;rp.pAttachments=att;rp.subpassCount=2;rp.pSubpasses=sp;
    rp.dependencyCount=2;rp.pDependencies=deps;
    VkRenderPass pass;
    CHECK(vkCreateRenderPass(dev,&rp,nullptr,&pass));
    VkFramebufferCreateInfo fi{VK_STRUCTURE_TYPE_FRAMEBUFFER_CREATE_INFO};
    fi.renderPass=pass;fi.attachmentCount=3;fi.pAttachments=view;
    fi.width=W;fi.height=H;fi.layers=1;
    VkFramebuffer fb;
    CHECK(vkCreateFramebuffer(dev,&fi,nullptr,&fb));
    VkDescriptorSetLayoutBinding binding[2]{};
    for(uint32_t i=0;i<2;i++)binding[i]={i,VK_DESCRIPTOR_TYPE_INPUT_ATTACHMENT,1,VK_SHADER_STAGE_FRAGMENT_BIT,nullptr};
    VkDescriptorSetLayoutCreateInfo li{VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO};
    li.bindingCount=2;li.pBindings=binding;
    VkDescriptorSetLayout layout;
    CHECK(vkCreateDescriptorSetLayout(dev,&li,nullptr,&layout));
    VkDescriptorPoolSize size{VK_DESCRIPTOR_TYPE_INPUT_ATTACHMENT,2};
    VkDescriptorPoolCreateInfo dpi{VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO};
    dpi.maxSets=1;dpi.poolSizeCount=1;dpi.pPoolSizes=&size;
    VkDescriptorPool dp;
    CHECK(vkCreateDescriptorPool(dev,&dpi,nullptr,&dp));
    VkDescriptorSetAllocateInfo ds{VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO};
    ds.descriptorPool=dp;ds.descriptorSetCount=1;ds.pSetLayouts=&layout;
    VkDescriptorSet set;
    CHECK(vkAllocateDescriptorSets(dev,&ds,&set));
    for(uint32_t i=0;i<2;i++){
        VkDescriptorImageInfo info{VK_NULL_HANDLE,view[i],read};
        VkWriteDescriptorSet w{VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET};
        w.dstSet=set;w.dstBinding=i;w.descriptorType=VK_DESCRIPTOR_TYPE_INPUT_ATTACHMENT;
        w.descriptorCount=1;w.pImageInfo=&info;vkUpdateDescriptorSets(dev,1,&w,0,nullptr);
    }
    VkPipelineLayoutCreateInfo pl{VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO};
    pl.setLayoutCount=1;pl.pSetLayouts=&layout;
    VkPipelineLayout pipelineLayout;
    CHECK(vkCreatePipelineLayout(dev,&pl,nullptr,&pipelineLayout));
    VkShaderModule modules[3]{};
    const char* names[]={"tri.vert.spv","fill.frag.spv","read.frag.spv"};
    for(int i=0;i<3;i++){
        std::ifstream file(names[i],std::ios::binary|std::ios::ate);
        auto len=static_cast<std::streamoff>(file.tellg());
        if(len<=0||len%4) throw std::runtime_error("Build all shaders first");
        std::vector<uint32_t> code(len/4);
        file.seekg(0);if(!file.read(reinterpret_cast<char*>(code.data()),len))throw std::runtime_error("SPIR-V read");
        VkShaderModuleCreateInfo sm{VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO};
        sm.codeSize=len;sm.pCode=code.data();
        CHECK(vkCreateShaderModule(dev,&sm,nullptr,&modules[i]));
    }
    VkPipeline pipes[2];
    for(int i=0;i<2;i++){
        VkPipelineShaderStageCreateInfo stage[2]{};
        for(int j=0;j<2;j++){
            stage[j].sType=VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO;
            stage[j].stage=j?VK_SHADER_STAGE_FRAGMENT_BIT:VK_SHADER_STAGE_VERTEX_BIT;
            stage[j].module=modules[j?1+i:0];stage[j].pName="main";
        }
        VkPipelineVertexInputStateCreateInfo vi{VK_STRUCTURE_TYPE_PIPELINE_VERTEX_INPUT_STATE_CREATE_INFO};
        VkPipelineInputAssemblyStateCreateInfo ia{VK_STRUCTURE_TYPE_PIPELINE_INPUT_ASSEMBLY_STATE_CREATE_INFO};
        ia.topology=VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST;
        VkViewport vp{0,0,float(W),float(H),0,1};VkRect2D sc{{0,0},{W,H}};
        VkPipelineViewportStateCreateInfo vs{VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_STATE_CREATE_INFO};
        vs.viewportCount=vs.scissorCount=1;vs.pViewports=&vp;vs.pScissors=&sc;
        VkPipelineRasterizationStateCreateInfo rs{VK_STRUCTURE_TYPE_PIPELINE_RASTERIZATION_STATE_CREATE_INFO};
        rs.lineWidth=1;
        VkPipelineMultisampleStateCreateInfo ms{VK_STRUCTURE_TYPE_PIPELINE_MULTISAMPLE_STATE_CREATE_INFO};
        ms.rasterizationSamples=VK_SAMPLE_COUNT_1_BIT;
        VkPipelineColorBlendAttachmentState blend[2]{};
        for(auto& b:blend)b.colorWriteMask=15;
        VkPipelineColorBlendStateCreateInfo cb{VK_STRUCTURE_TYPE_PIPELINE_COLOR_BLEND_STATE_CREATE_INFO};
        cb.attachmentCount=sp[i].colorAttachmentCount;cb.pAttachments=blend;
        VkGraphicsPipelineCreateInfo ci{VK_STRUCTURE_TYPE_GRAPHICS_PIPELINE_CREATE_INFO};
        ci.stageCount=2;ci.pStages=stage;ci.pVertexInputState=&vi;ci.pInputAssemblyState=&ia;
        ci.pViewportState=&vs;ci.pRasterizationState=&rs;ci.pMultisampleState=&ms;ci.pColorBlendState=&cb;
        ci.layout=pipelineLayout;ci.renderPass=pass;ci.subpass=i;
        CHECK(vkCreateGraphicsPipelines(dev,VK_NULL_HANDLE,1,&ci,nullptr,&pipes[i]));
    }
    VkCommandPoolCreateInfo pi{VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO};
    pi.queueFamilyIndex=family;
    VkCommandPool pool;
    CHECK(vkCreateCommandPool(dev,&pi,nullptr,&pool));
    VkCommandBufferAllocateInfo ca{VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO};
    ca.commandPool=pool;ca.commandBufferCount=1;
    VkCommandBuffer cmd;
    CHECK(vkAllocateCommandBuffers(dev,&ca,&cmd));
    VkCommandBufferBeginInfo start{VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO};
    CHECK(vkBeginCommandBuffer(cmd,&start));
    VkRenderPassBeginInfo begin{VK_STRUCTURE_TYPE_RENDER_PASS_BEGIN_INFO};
    begin.renderPass=pass;begin.framebuffer=fb;begin.renderArea.extent={W,H};
    vkCmdBeginRenderPass(cmd,&begin,VK_SUBPASS_CONTENTS_INLINE);
    vkCmdBindPipeline(cmd,VK_PIPELINE_BIND_POINT_GRAPHICS,pipes[0]);
    vkCmdDraw(cmd,3,1,0,0);
    vkCmdNextSubpass(cmd,VK_SUBPASS_CONTENTS_INLINE);
    vkCmdBindPipeline(cmd,VK_PIPELINE_BIND_POINT_GRAPHICS,pipes[1]);
    vkCmdBindDescriptorSets(cmd,VK_PIPELINE_BIND_POINT_GRAPHICS,pipelineLayout,0,1,&set,0,nullptr);
    vkCmdDraw(cmd,3,1,0,0);
    vkCmdEndRenderPass(cmd);
    VkBufferImageCopy copy{};
    copy.imageSubresource={VK_IMAGE_ASPECT_COLOR_BIT,0,0,1};copy.imageExtent={W,H,1};
    vkCmdCopyImageToBuffer(cmd,img[2],VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,buf,1,&copy);
    VkMemoryBarrier barrier{VK_STRUCTURE_TYPE_MEMORY_BARRIER};
    barrier.srcAccessMask=VK_ACCESS_TRANSFER_WRITE_BIT;barrier.dstAccessMask=VK_ACCESS_HOST_READ_BIT;
    vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_TRANSFER_BIT,VK_PIPELINE_STAGE_HOST_BIT,0,
                         1,&barrier,0,nullptr,0,nullptr);
    CHECK(vkEndCommandBuffer(cmd));
    VkSubmitInfo si{VK_STRUCTURE_TYPE_SUBMIT_INFO};
    si.commandBufferCount=1;si.pCommandBuffers=&cmd;
    CHECK(vkQueueSubmit(queue,1,&si,VK_NULL_HANDLE));
    CHECK(vkQueueWaitIdle(queue));
    const auto* pixels=static_cast<const unsigned char*>(ptr);
    uint32_t errors=0;
    for(uint32_t y=0;y<H;y++)for(uint32_t x=0;x<W;x++){
        uint32_t ref[]={x,x+y,y+(x^y),123};
        for(int c=0;c<4;c++)errors+=pixels[4*(W*y+x)+c]!=ref[c];
    }
    std::cout<<"pixels="<<W*H<<" channels="<<4*W*H<<" errors="<<errors<<"\n";
    vkDestroyCommandPool(dev,pool,nullptr);
    for(auto p:pipes)vkDestroyPipeline(dev,p,nullptr);
    for(auto m:modules)vkDestroyShaderModule(dev,m,nullptr);
    vkDestroyPipelineLayout(dev,pipelineLayout,nullptr);
    vkDestroyDescriptorPool(dev,dp,nullptr);
    vkDestroyDescriptorSetLayout(dev,layout,nullptr);
    vkDestroyFramebuffer(dev,fb,nullptr);vkDestroyRenderPass(dev,pass,nullptr);
    for(int i=0;i<3;i++){
        vkDestroyImageView(dev,view[i],nullptr);vkDestroyImage(dev,img[i],nullptr);
        vkFreeMemory(dev,backing[i],nullptr);
    }
    vkUnmapMemory(dev,mem);vkDestroyBuffer(dev,buf,nullptr);vkFreeMemory(dev,mem,nullptr);
    vkDestroyDevice(dev,nullptr);vkDestroyInstance(inst,nullptr);
    return errors?1:0;
} catch(const std::exception& e) {std::cerr<<e.what()<<'\n';return 1;}
