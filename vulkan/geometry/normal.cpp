// C++17, Vulkan 1.1. Run from the directory containing normal.spv.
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
        for(uint32_t j=0;j<n;j++) if(qp[j].queueFlags&VK_QUEUE_COMPUTE_BIT) {
            gpu=g; family=j; break;
        }
        if(gpu) break;
    }
    if(!gpu) throw std::runtime_error("No Vulkan 1.1 compute queue");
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
    bi.size=8192; bi.usage=VK_BUFFER_USAGE_STORAGE_BUFFER_BIT;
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
    auto data=static_cast<uint32_t*>(ptr);
    VkDescriptorSetLayoutBinding binding{0,VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,1,VK_SHADER_STAGE_COMPUTE_BIT,nullptr};
    VkDescriptorSetLayoutCreateInfo li{VK_STRUCTURE_TYPE_DESCRIPTOR_SET_LAYOUT_CREATE_INFO};
    li.bindingCount=1; li.pBindings=&binding;
    VkDescriptorSetLayout layout;
    CHECK(vkCreateDescriptorSetLayout(dev,&li,nullptr,&layout));
    VkDescriptorPoolSize size{VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,1};
    VkDescriptorPoolCreateInfo dpi{VK_STRUCTURE_TYPE_DESCRIPTOR_POOL_CREATE_INFO};
    dpi.maxSets=1; dpi.poolSizeCount=1; dpi.pPoolSizes=&size;
    VkDescriptorPool dp;
    CHECK(vkCreateDescriptorPool(dev,&dpi,nullptr,&dp));
    VkDescriptorSetAllocateInfo ds{VK_STRUCTURE_TYPE_DESCRIPTOR_SET_ALLOCATE_INFO};
    ds.descriptorPool=dp; ds.descriptorSetCount=1; ds.pSetLayouts=&layout;
    VkDescriptorSet set;
    CHECK(vkAllocateDescriptorSets(dev,&ds,&set));
    VkDescriptorBufferInfo db{buf,0,bi.size};
    VkWriteDescriptorSet write{VK_STRUCTURE_TYPE_WRITE_DESCRIPTOR_SET};
    write.dstSet=set; write.descriptorCount=1; write.descriptorType=binding.descriptorType; write.pBufferInfo=&db;
    vkUpdateDescriptorSets(dev,1,&write,0,nullptr);
    VkPushConstantRange range{VK_SHADER_STAGE_COMPUTE_BIT,0,8};
    VkPipelineLayoutCreateInfo pl{VK_STRUCTURE_TYPE_PIPELINE_LAYOUT_CREATE_INFO};
    pl.setLayoutCount=1; pl.pSetLayouts=&layout; pl.pushConstantRangeCount=1; pl.pPushConstantRanges=&range;
    VkPipelineLayout pipelineLayout;
    CHECK(vkCreatePipelineLayout(dev,&pl,nullptr,&pipelineLayout));
    std::ifstream file("normal.spv",std::ios::binary|std::ios::ate);
    auto len=static_cast<std::streamoff>(file.tellg());
    if(len<=0||len%4) throw std::runtime_error("Build normal.spv first");
    std::vector<uint32_t> code(len/4);
    file.seekg(0); if(!file.read(reinterpret_cast<char*>(code.data()),len)) throw std::runtime_error("SPIR-V read");
    VkShaderModuleCreateInfo sm{VK_STRUCTURE_TYPE_SHADER_MODULE_CREATE_INFO};
    sm.codeSize=len; sm.pCode=code.data();
    VkShaderModule module;
    CHECK(vkCreateShaderModule(dev,&sm,nullptr,&module));
    VkComputePipelineCreateInfo ci{VK_STRUCTURE_TYPE_COMPUTE_PIPELINE_CREATE_INFO};
    ci.stage.sType=VK_STRUCTURE_TYPE_PIPELINE_SHADER_STAGE_CREATE_INFO;
    ci.stage.stage=VK_SHADER_STAGE_COMPUTE_BIT; ci.stage.module=module; ci.stage.pName="main"; ci.layout=pipelineLayout;
    VkPipeline pipeline;
    CHECK(vkCreateComputePipelines(dev,VK_NULL_HANDLE,1,&ci,nullptr,&pipeline));
    VkCommandPoolCreateInfo poolInfo{VK_STRUCTURE_TYPE_COMMAND_POOL_CREATE_INFO};
    poolInfo.queueFamilyIndex=family; poolInfo.flags=VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT;
    VkCommandPool pool;
    CHECK(vkCreateCommandPool(dev,&poolInfo,nullptr,&pool));
    VkCommandBufferAllocateInfo cb{VK_STRUCTURE_TYPE_COMMAND_BUFFER_ALLOCATE_INFO};
    cb.commandPool=pool; cb.commandBufferCount=1;
    VkCommandBuffer cmd;
    CHECK(vkAllocateCommandBuffers(dev,&cb,&cmd));
    VkFenceCreateInfo fi{VK_STRUCTURE_TYPE_FENCE_CREATE_INFO};
    VkFence fence;
    CHECK(vkCreateFence(dev,&fi,nullptr,&fence));
    static_assert(sizeof(float)==4);
    for(uint32_t count:{1u,63u,64u,65u,129u}) {
        struct Params { uint32_t count; float eps; } args{count,1e-6f};
        static_assert(sizeof(Params)==8);
        const auto groups=(count+63)/64;
        std::vector<float> rows(2048,-777.0f);
        for(uint32_t i=0;i<count;i++) {
            // sx, sy, shear. Case 0 is the worked example in the chapter.
            rows[12*i]=i==0 ? 2.f : float(int(i%9)-4)*0.5f;
            rows[12*i+1]=i==0 ? 1.f : float(1+i%4)*0.5f;
            rows[12*i+2]=i==0 ? 0.f : float(int(i%7)-3)*0.25f;
        }
        std::memcpy(ptr,rows.data(),8192);
        VkCommandBufferBeginInfo begin{VK_STRUCTURE_TYPE_COMMAND_BUFFER_BEGIN_INFO};
        CHECK(vkBeginCommandBuffer(cmd,&begin));
        vkCmdBindPipeline(cmd,VK_PIPELINE_BIND_POINT_COMPUTE,pipeline);
        vkCmdBindDescriptorSets(cmd,VK_PIPELINE_BIND_POINT_COMPUTE,pipelineLayout,0,1,&set,0,nullptr);
        vkCmdPushConstants(cmd,pipelineLayout,VK_SHADER_STAGE_COMPUTE_BIT,0,8,&args);
        vkCmdDispatch(cmd,groups,1,1);
        VkMemoryBarrier mb{VK_STRUCTURE_TYPE_MEMORY_BARRIER};
        mb.srcAccessMask=VK_ACCESS_SHADER_WRITE_BIT; mb.dstAccessMask=VK_ACCESS_HOST_READ_BIT;
        vkCmdPipelineBarrier(cmd,VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,VK_PIPELINE_STAGE_HOST_BIT,0,1,&mb,0,nullptr,0,nullptr);
        CHECK(vkEndCommandBuffer(cmd));
        VkSubmitInfo submit{VK_STRUCTURE_TYPE_SUBMIT_INFO};
        submit.commandBufferCount=1; submit.pCommandBuffers=&cmd;
        CHECK(vkQueueSubmit(queue,1,&submit,fence));
        CHECK(vkWaitForFences(dev,1,&fence,VK_TRUE,UINT64_MAX));
        CHECK(vkResetFences(dev,1,&fence));
        std::vector<float> out(2048);
        std::memcpy(out.data(),ptr,8192);
        int rejected=0;
        double worst=0;
        for(uint32_t i=0;i<count;i++) {
            const auto k=i*12;
            double a=rows[k],b=rows[k+1],c=rows[k+2],det=a*b;
            double ref[8]={};
            if(std::abs(det)<=args.eps) ++rejected;
            else {
                // A*t = (a+c,b). Its oriented perpendicular is the reference.
                double len=std::hypot(a+c,b), sign=det>0 ? 1.0:-1.0;
                ref[0]=-sign*b/len; ref[1]=sign*(a+c)/len;
                ref[3]=sign;
                double w=std::hypot(c-a,b);
                ref[4]=(c-a)/w; ref[5]=b/w;
                ref[6]=((a+c)*ref[4]+b*ref[5])/len; ref[7]=det;
            }
            for(int j=0;j<4;j++) if(rows[k+j]!=out[k+j]) throw std::runtime_error("input changed");
            for(int j=0;j<8;j++) {
                double error=std::abs(out[k+4+j]-ref[j]);
                if(!std::isfinite(error)||error>1e-5) throw std::runtime_error("geometry mismatch");
                worst=std::max(worst,error);
            }
        }
        for(uint32_t j=count*12;j<2048;j++)
            if(out[j]!=-777.f) throw std::runtime_error("guard mismatch");
        std::cout<<"N="<<count<<" rejected="<<rejected<<" maxAbs="<<worst
                 <<" firstDots="<<out[6]<<","<<out[10]<<" PASS\n";
    }
    vkDestroyFence(dev,fence,nullptr);
    vkDestroyCommandPool(dev,pool,nullptr);
    vkDestroyPipeline(dev,pipeline,nullptr);
    vkDestroyShaderModule(dev,module,nullptr);
    vkDestroyPipelineLayout(dev,pipelineLayout,nullptr);
    vkDestroyDescriptorPool(dev,dp,nullptr);
    vkDestroyDescriptorSetLayout(dev,layout,nullptr);
    vkUnmapMemory(dev,mem); vkDestroyBuffer(dev,buf,nullptr); vkFreeMemory(dev,mem,nullptr);
    vkDestroyDevice(dev,nullptr); vkDestroyInstance(inst,nullptr);
    return 0;
} catch(const std::exception& e) {std::cerr<<e.what()<<'\n';return 1;}
